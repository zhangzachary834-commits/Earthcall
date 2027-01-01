#include "Singularity/Storage/Serialization/ConstructedBeing/ObjectSerialization.hpp"
#include "ConstructedBeing/Singular/Object/Object.hpp"

#include <cassert>
#include <cmath>
#include <iostream>
#include <memory>

int main() {
    std::cout << "Testing sanitizeLegacyMassAttribute error and migration paths..." << std::endl;

    // Case 1: No mass attribute
    {
        auto obj = std::make_shared<Object>();
        assert(!sanitizeLegacyMassAttribute(*obj));
        PropertyValue v;
        assert(!obj->getDynamicProperty("mass", v));
    }

    // Case 2: Valid mass attribute migrates to float dynamic property
    {
        auto obj = std::make_shared<Object>();
        obj->setAttribute("mass", "10.5");
        assert(sanitizeLegacyMassAttribute(*obj));
        PropertyValue v;
        assert(obj->getDynamicProperty("mass", v));
        assert(std::abs(std::get<float>(v) - 10.5f) < 1e-5f);
    }

    // Case 3: Invalid mass attribute (non-numeric string)
    {
        auto obj = std::make_shared<Object>();
        obj->setAttribute("mass", "invalid_mass");
        assert(!sanitizeLegacyMassAttribute(*obj));
        PropertyValue v;
        assert(!obj->getDynamicProperty("mass", v));
    }

    // Case 4: Negative or zero mass attribute
    {
        auto obj = std::make_shared<Object>();
        obj->setAttribute("mass", "-10.0");
        assert(!sanitizeLegacyMassAttribute(*obj));
        obj->setAttribute("mass", "0.0");
        assert(!sanitizeLegacyMassAttribute(*obj));
        PropertyValue v;
        assert(!obj->getDynamicProperty("mass", v));
    }

    // Case 5: Infinity or NaN
    {
        auto obj = std::make_shared<Object>();
        obj->setAttribute("mass", "inf");
        assert(!sanitizeLegacyMassAttribute(*obj));
        obj->setAttribute("mass", "nan");
        assert(!sanitizeLegacyMassAttribute(*obj));
        PropertyValue v;
        assert(!obj->getDynamicProperty("mass", v));
    }

    // Case 6: Out of range mass attribute (std::out_of_range in std::stof)
    {
        auto obj = std::make_shared<Object>();
        obj->setAttribute("mass", "1e1000000");
        assert(!sanitizeLegacyMassAttribute(*obj));
        PropertyValue v;
        assert(!obj->getDynamicProperty("mass", v));
    }

    // Case 7: Existing authored dynamic property "mass" is not overwritten
    {
        auto obj = std::make_shared<Object>();
        obj->setAttribute("mass", "10.5");
        obj->setDynamicProperty("mass", PropertyValue(42.0f));
        assert(!sanitizeLegacyMassAttribute(*obj));
        PropertyValue v;
        assert(obj->getDynamicProperty("mass", v));
        assert(std::abs(std::get<float>(v) - 42.0f) < 1e-5f);
    }

    std::cout << "All legacy mass attribute sanitizer tests passed!" << std::endl;
    return 0;
}
