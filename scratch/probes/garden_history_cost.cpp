// Test-only. Read the nine serialized field Properties of one original
// from stdin. Measure the native field decoder, excluding JSON parsing and
// rendering. Keep at most ten records alive so the baseline is safe on a laptop.
#include "ConstructedBeing/Singular/Property/PropertyValueJson.hpp"
#include "Singularity/OntoMath/Field.hpp"
#include <chrono>
#include <iostream>
#include <sys/resource.h>
#include <vector>

int main(int argc,char** argv) {
    const auto fields=nlohmann::json::parse(std::cin);
    if (argc==2 && std::string(argv[1])=="--canonical") {
        std::cout<<propertyValueToJson(propertyValueFromJson(fields)).dump();
        return 0;
    }
    if (!fields.is_array() || fields.size()!=9) return 1;
    using Clock=std::chrono::steady_clock;
    std::vector<PropertyValue> batch;
    batch.reserve(90);
    size_t pieces=0, textBytes=0;
    const auto start=Clock::now();
    for(int n=1;n<=1000;++n) {
        for(const auto& field:fields) {
            batch.push_back(propertyValueFromJson(field));
            if (auto* text=std::get_if<std::string>(&batch.back())) {
                textBytes+=text->size();
                continue;
            }
            const auto& vf=std::get<std::shared_ptr<OntoMath::VectorField>>(batch.back());
            if (!vf || vf->astDefinition.pieces.empty()) return 2;
            pieces+=vf->astDefinition.pieces.size();
        }
        if (n%10==0) batch.clear();
        if (n==10 || n==100 || n==1000) {
            const double elapsed=std::chrono::duration<double>(Clock::now()-start).count();
            rusage usage{};
            if (getrusage(RUSAGE_SELF,&usage)) return 3;
            std::cout<<"count="<<n<<" pieces="<<pieces<<" seconds="<<elapsed
                     <<" textBytes="<<textBytes<<" maxrss="<<usage.ru_maxrss<<std::endl;
        }
    }
}
