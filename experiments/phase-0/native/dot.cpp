// Native OpenFHE research worker, public weights, encrypted input.
#include "openfhe.h"
#include <chrono>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <random>
#include <stdexcept>
#include <vector>

using namespace lbcrypto;
using Clock = std::chrono::steady_clock;
double elapsed(Clock::time_point start) {
    return std::chrono::duration<double, std::milli>(Clock::now()-start).count();
}
int main(int argc, char** argv) {
    try {
        const int n = argc > 1 ? std::stoi(argv[1]) : 32;
        const int reps = argc > 2 ? std::stoi(argv[2]) : 30;
        if (n < 2 || n > 1024 || reps < 1 || reps > 10000 || argc > 3)
            throw std::invalid_argument("usage: blindbench-dot [features 2..1024] [repetitions 1..10000]");
        unsigned slots = 1;
        while (slots < static_cast<unsigned>(n)) slots *= 2;
        constexpr unsigned seed = 42;
        std::mt19937 rng(seed);
        auto value = [&](){ return 2.0 * (double(rng()) / double(std::mt19937::max())) - 1.0; };
        std::vector<double> w(slots, 0.0);
        for (int i=0; i<n; ++i) w[i]=value();
        CCParams<CryptoContextCKKSRNS> p;
        p.SetMultiplicativeDepth(1);
        p.SetScalingModSize(40);
        p.SetBatchSize(slots);
        p.SetSecurityLevel(HEStd_128_classic);
        auto t=Clock::now();
        auto cc=GenCryptoContext(p);
        for (auto f : {PKE, KEYSWITCH, LEVELEDSHE, ADVANCEDSHE}) cc->Enable(f);
        auto context=elapsed(t);
        t=Clock::now();
        auto keys=cc->KeyGen();
        auto keygen=elapsed(t);
        if (!keys.good()) throw std::runtime_error("keygen failed");
        t=Clock::now();
        cc->EvalSumKeyGen(keys.secretKey);
        auto evalkeys=elapsed(t);
        auto weights=cc->MakeCKKSPackedPlaintext(w);
        bool ok=true;
        std::ostringstream rows;
        rows << std::setprecision(17);
        double max_error=0;
        for (int k=-3;k<reps;++k) {
            std::vector<double> x(slots,0.0);
            for (int i=0;i<n;++i) x[i]=value();
            t=Clock::now();
            long double ref=0;
            for (int i=0;i<n;++i) ref+=static_cast<long double>(x[i])*w[i];
            double reference=static_cast<double>(ref), plain_ms=elapsed(t);
            auto start=Clock::now();
            t=Clock::now(); auto pt=cc->MakeCKKSPackedPlaintext(x); auto encode=elapsed(t);
            t=Clock::now(); auto ct=cc->Encrypt(keys.publicKey,pt); auto encrypt=elapsed(t);
            t=Clock::now(); auto res=cc->EvalSum(cc->EvalMult(ct,weights),slots); auto eval=elapsed(t);
            t=Clock::now(); Plaintext decoded; auto dr=cc->Decrypt(keys.secretKey,res,&decoded);
            if (!dr.isValid) throw std::runtime_error("decryption failed");
            decoded->SetLength(1); auto actual=decoded->GetRealPackedValue().at(0); auto decrypt=elapsed(t);
            auto end=elapsed(start);
            if (!std::isfinite(actual)) throw std::runtime_error("non-finite result");
            auto error=std::abs(reference-actual);
            bool pass=error<=1e-5+1e-5*std::abs(reference);
            ok &= pass;
            if(k<0) continue;
            max_error=std::max(max_error,error);
            if(k>0) rows << ',';
            rows << "{\"reference\":" << reference << ",\"decrypted\":" << actual
                 << ",\"absolute_error\":" << error << ",\"pass\":" << (pass?"true":"false")
                 << ",\"plaintext_ms\":" << plain_ms << ",\"encoding_ms\":" << encode
                 << ",\"encryption_ms\":" << encrypt << ",\"evaluation_ms\":" << eval
                 << ",\"decryption_and_decode_ms\":" << decrypt << ",\"local_end_to_end_ms\":" << end << '}';
        }
        std::cout << std::setprecision(17) << "{\"schema_version\":\"0.1-native\",\"status\":\""
                  << (ok?"pass":"fail") << "\",\"backend\":\"OpenFHE C++\",\"scheme\":\"CKKS\","
                  << "\"features\":" << n << ",\"repetitions\":" << reps << ",\"warmups\":3,\"seed\":" << seed
                  << ",\"ring_dimension\":" << cc->GetRingDimension() << ",\"slots\":" << slots
                  << ",\"depth\":1,\"scale_bits\":40,\"security_target_bits\":128,"
                  << "\"security_validation\":\"OpenFHE HEStd_128_classic automatic selection; not audited\","
                  << "\"context_ms\":" << context << ",\"keygen_ms\":" << keygen
                  << ",\"evaluation_keygen_ms\":" << evalkeys << ",\"max_absolute_error\":" << max_error
                  << ",\"samples\":[" << rows.str() << "]}\n";
        return ok?0:1;
    } catch(const std::exception& e) {
        std::cerr << "benchmark failed: " << e.what() << '\n';
        return 2;
    }
}
