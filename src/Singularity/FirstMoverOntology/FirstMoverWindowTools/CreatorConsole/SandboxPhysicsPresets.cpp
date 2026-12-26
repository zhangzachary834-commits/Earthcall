#include "SandboxPhysicsPresets.hpp"

#include "Person/Person.hpp"
#include "Singularity/OntoMath/CurveModel.hpp"
#include "Singularity/OntoMath/ScalarForm.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/ActionModel.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/ConditionModel.hpp"

namespace SandboxPhysicsPresets {
namespace {

std::shared_ptr<OntoMath::MathNode> scalarNode(OntoMath::ScalarForm form) {
    auto node = std::make_shared<OntoMath::MathNode>();
    node->op = OntoMath::MathNode::Op::ScalarLeaf;
    node->scalarForm = std::move(form);
    return node;
}

// Guard that holds iff the subject is an Object carrying the named vec3
// dynamic property with a finite Y component (never matches static beings
// that lack that authored property).
ConditionNode hasVectorProperty(const std::string& propName) {
    const std::string yPath = propName + ".y";
    return ConditionNode::any({
        ConditionNode::compare(yPath, ConditionNode::Op::Ge, PropertyValue(0.0)),
        ConditionNode::compare(yPath, ConditionNode::Op::Lt, PropertyValue(0.0))
    });
}

ConditionNode objectWithProperty(const std::string& propName) {
    return ConditionNode::all({
        ConditionNode::isKind(ConditionNode::BeingKind::Object),
        hasVectorProperty(propName)
    });
}

ConditionNode isSoundEmitter() {
    ConditionNode c;
    c.kind = ConditionNode::Kind::Compare;
    c.path = PropertyPath::parse("acoustic.isSoundEmitter");
    c.operand = PropertyValue(std::string("true"));
    c.op = ConditionNode::Op::Eq;
    return c;
}

} // namespace

std::vector<std::shared_ptr<Law>> createKinematicsLaws(Person& author) {
    std::vector<std::shared_ptr<Law>> laws;

    // 1. Linear gravity: velocity := velocity + (0, -9.81, 0) * dt
    {
        auto gravity = std::make_shared<Law>("sandbox: linear gravity");
        gravity->setLawIdentifier("law-linear-gravity");
        gravity->setActivation(Law::Activation::WhileTrue);
        gravity->setScope(Law::Scope::Everyone);
        gravity->setConditionModel(objectWithProperty("velocity"));

        auto gNode = std::make_shared<OntoMath::MathNode>();
        gNode->op = OntoMath::MathNode::Op::VectorConstruct;
        auto makeConstant = [](double val) {
            auto node = std::make_unique<OntoMath::MathNode>();
            node->op = OntoMath::MathNode::Op::ScalarLeaf;
            node->scalarForm = OntoMath::ScalarForm::constant(val);
            return node;
        };
        gNode->children.push_back(makeConstant(0.0));
        gNode->children.push_back(makeConstant(-9.81));
        gNode->children.push_back(makeConstant(0.0));

        gravity->setActionModel(ActionNode::flow(
            "velocity", OntoMath::Piecewise::continuous(gNode), MathBindings{}));
        gravity->addAuthor(author);
        laws.push_back(gravity);
    }

    // 2. Linear kinematics: position := position + velocity * dt
    {
        auto integration = std::make_shared<Law>("sandbox: linear kinematics");
        integration->setLawIdentifier("law-linear-kinematics");
        integration->setActivation(Law::Activation::WhileTrue);
        integration->setScope(Law::Scope::Everyone);
        integration->setConditionModel(objectWithProperty("velocity"));

        auto vNode = std::make_shared<OntoMath::MathNode>();
        vNode->op = OntoMath::MathNode::Op::ValueLeaf;
        vNode->variableName = "v";

        MathBindings intBindings;
        intBindings["v"] = PropertyPath::parse("velocity");

        integration->setActionModel(ActionNode::flow(
            "position", OntoMath::Piecewise::continuous(vNode), intBindings));
        integration->addAuthor(author);
        laws.push_back(integration);
    }

    // 3. Angular kinematics: rotation := rotation + angularVelocity * dt
    {
        auto rotKinematics = std::make_shared<Law>("sandbox: angular kinematics");
        rotKinematics->setLawIdentifier("law-angular-kinematics");
        rotKinematics->setActivation(Law::Activation::WhileTrue);
        rotKinematics->setScope(Law::Scope::Everyone);
        rotKinematics->setConditionModel(objectWithProperty("angularVelocity"));

        auto omegaNode = std::make_shared<OntoMath::MathNode>();
        omegaNode->op = OntoMath::MathNode::Op::ValueLeaf;
        omegaNode->variableName = "omega";

        MathBindings rotBindings;
        rotBindings["omega"] = PropertyPath::parse("angularVelocity");

        rotKinematics->setActionModel(ActionNode::flow(
            "rotation", OntoMath::Piecewise::continuous(omegaNode), rotBindings));
        rotKinematics->addAuthor(author);
        laws.push_back(rotKinematics);
    }

    // 4. Angular damping: angularVelocity := angularVelocity - 0.5 * angularVelocity * dt
    {
        auto dampLaw = std::make_shared<Law>("sandbox: angular damping");
        dampLaw->setLawIdentifier("law-angular-damping");
        dampLaw->setActivation(Law::Activation::WhileTrue);
        dampLaw->setScope(Law::Scope::Everyone);
        dampLaw->setConditionModel(objectWithProperty("angularVelocity"));

        auto dampOmega = std::make_unique<OntoMath::MathNode>();
        dampOmega->op = OntoMath::MathNode::Op::ValueLeaf;
        dampOmega->variableName = "omega";

        auto scaleNode = std::make_shared<OntoMath::MathNode>();
        scaleNode->op = OntoMath::MathNode::Op::Scale;
        scaleNode->children.push_back(std::move(dampOmega));

        auto dragConst = std::make_unique<OntoMath::MathNode>();
        dragConst->op = OntoMath::MathNode::Op::ScalarLeaf;
        dragConst->scalarForm = OntoMath::ScalarForm::constant(-0.5);
        scaleNode->children.push_back(std::move(dragConst));

        MathBindings dampBindings;
        dampBindings["omega"] = PropertyPath::parse("angularVelocity");

        dampLaw->setActionModel(ActionNode::flow(
            "angularVelocity", OntoMath::Piecewise::continuous(scaleNode), dampBindings));
        dampLaw->addAuthor(author);
        laws.push_back(dampLaw);
    }

    // 5. Gravity tilt: off-center centerOfMass generates gravitational torque
    {
        auto tiltLaw = std::make_shared<Law>("sandbox: gravity tilt");
        tiltLaw->setLawIdentifier("law-gravity-tilt");
        tiltLaw->setActivation(Law::Activation::WhileTrue);
        tiltLaw->setScope(Law::Scope::Everyone);
        tiltLaw->setConditionModel(ConditionNode::all({
            ConditionNode::isKind(ConditionNode::BeingKind::Object),
            hasVectorProperty("angularVelocity"),
            hasVectorProperty("centerOfMass")
        }));

        auto crossNode = std::make_unique<OntoMath::MathNode>();
        crossNode->op = OntoMath::MathNode::Op::Cross;

        auto comNode = std::make_unique<OntoMath::MathNode>();
        comNode->op = OntoMath::MathNode::Op::ValueLeaf;
        comNode->variableName = "com";

        auto gNode = std::make_unique<OntoMath::MathNode>();
        gNode->op = OntoMath::MathNode::Op::VectorConstruct;
        auto makeConstant = [](double val) {
            auto node = std::make_unique<OntoMath::MathNode>();
            node->op = OntoMath::MathNode::Op::ScalarLeaf;
            node->scalarForm = OntoMath::ScalarForm::constant(val);
            return node;
        };
        gNode->children.push_back(makeConstant(0.0));
        gNode->children.push_back(makeConstant(-9.81));
        gNode->children.push_back(makeConstant(0.0));

        crossNode->children.push_back(std::move(comNode));
        crossNode->children.push_back(std::move(gNode));

        auto alphaNode = std::make_shared<OntoMath::MathNode>();
        alphaNode->op = OntoMath::MathNode::Op::Scale;
        alphaNode->children.push_back(std::move(crossNode));
        alphaNode->children.push_back(makeConstant(229.183118));

        MathBindings tiltBindings;
        tiltBindings["com"] = PropertyPath::parse("centerOfMass");

        tiltLaw->setActionModel(ActionNode::flow(
            "angularVelocity", OntoMath::Piecewise::continuous(alphaNode), tiltBindings));
        tiltLaw->addAuthor(author);
        laws.push_back(tiltLaw);
    }

    // 6. Rolling coupling: linear horizontal velocity -> roll rate
    {
        auto rollLaw = std::make_shared<Law>("sandbox: rolling coupling");
        rollLaw->setLawIdentifier("law-rolling-coupling");
        rollLaw->setActivation(Law::Activation::WhileTrue);
        rollLaw->setScope(Law::Scope::Everyone);
        rollLaw->setConditionModel(ConditionNode::all({
            ConditionNode::isKind(ConditionNode::BeingKind::Object),
            hasVectorProperty("angularVelocity"),
            hasVectorProperty("velocity")
        }));

        auto rollNode = std::make_shared<OntoMath::MathNode>();
        rollNode->op = OntoMath::MathNode::Op::VectorConstruct;

        auto rollX = std::make_unique<OntoMath::MathNode>();
        rollX->op = OntoMath::MathNode::Op::ScalarLeaf;
        rollX->scalarForm = OntoMath::ScalarForm::variable("vz", 1.0, 114.591559);

        auto rollY = std::make_unique<OntoMath::MathNode>();
        rollY->op = OntoMath::MathNode::Op::ScalarLeaf;
        rollY->scalarForm = OntoMath::ScalarForm::constant(0.0);

        auto rollZ = std::make_unique<OntoMath::MathNode>();
        rollZ->op = OntoMath::MathNode::Op::ScalarLeaf;
        rollZ->scalarForm = OntoMath::ScalarForm::variable("vx", 1.0, -114.591559);

        rollNode->children.push_back(std::move(rollX));
        rollNode->children.push_back(std::move(rollY));
        rollNode->children.push_back(std::move(rollZ));

        MathBindings rollBindings;
        rollBindings["vx"] = PropertyPath::parse("velocity.x");
        rollBindings["vz"] = PropertyPath::parse("velocity.z");

        rollLaw->setActionModel(ActionNode::map(
            "angularVelocity", OntoMath::Piecewise::continuous(rollNode), rollBindings));
        rollLaw->addAuthor(author);
        laws.push_back(rollLaw);
    }

    return laws;
}

std::vector<std::shared_ptr<Law>> createAcousticsLaws(Person& author) {
    std::vector<std::shared_ptr<Law>> laws;

    // 1. Contact-began -> spawn sound emitter
    {
        auto acoustics = std::make_shared<Law>("sandbox: contact acoustics");
        acoustics->setLawIdentifier("physics-acoustics");
        acoustics->setActivation(Law::Activation::OnEvent);
        acoustics->ecaLoop().eventType = "contact-began";
        acoustics->setScope(Law::Scope::Subject);
        acoustics->setActionModel(ActionNode::spawn("concept-sound-emitter"));
        acoustics->addAuthor(author);
        laws.push_back(acoustics);
    }

    // 2. Acoustic ADSR envelope
    {
        auto envelope = std::make_shared<Law>("sandbox: acoustics envelope");
        envelope->setLawIdentifier("physics-acoustics-envelope");
        envelope->setActivation(Law::Activation::WhileTrue);
        envelope->setScope(Law::Scope::Everyone);
        envelope->setConditionModel(isSoundEmitter());

        OntoMath::Piecewise::Piece attackPiece;
        attackPiece.hasLo = true; attackPiece.lo = 0.0;  attackPiece.includeLo = true;
        attackPiece.hasHi = true; attackPiece.hi = 0.05; attackPiece.includeHi = false;
        attackPiece.mathNode = scalarNode(OntoMath::ScalarForm::variable("t", 1.0, 20.0));

        OntoMath::Piecewise::Piece decayPiece;
        decayPiece.hasLo = true; decayPiece.lo = 0.05; decayPiece.includeLo = true;
        decayPiece.hasHi = true; decayPiece.hi = 0.5;  decayPiece.includeHi = true;
        decayPiece.mathNode = scalarNode(
            OntoMath::ScalarForm::constant(1.11111111)
                .plus(OntoMath::ScalarForm::variable("t", 1.0, -2.22222222)));

        OntoMath::Piecewise envelopeFunc;
        envelopeFunc.inputVariable = "t";
        envelopeFunc.pieces.push_back(attackPiece);
        envelopeFunc.pieces.push_back(decayPiece);

        MathBindings envBindings;
        envBindings["t"] = PropertyPath::parse("time.sinceApplied");

        envelope->setActionModel(
            ActionNode::map("acoustic.amplitude", envelopeFunc, envBindings));
        envelope->addAuthor(author);
        laws.push_back(envelope);
    }

    // 3. Acoustic vibrato LFO
    {
        auto vibrato = std::make_shared<Law>("sandbox: acoustics vibrato");
        vibrato->setLawIdentifier("physics-acoustics-vibrato");
        vibrato->setActivation(Law::Activation::WhileTrue);
        vibrato->setScope(Law::Scope::Everyone);
        vibrato->setConditionModel(isSoundEmitter());

        MathBindings vibBindings;
        vibBindings["t"] = PropertyPath::parse("time.sinceApplied");
        vibBindings["base"] = PropertyPath::parse("acoustic.baseFrequency");

        vibrato->setActionModel(ActionNode::map(
            "acoustic.frequency",
            OntoMath::Piecewise::continuous(scalarNode(
                OntoMath::ScalarForm::sinusoid(20.0, 2.38732414, 0.0, 0.0, "t")
                    .plus(OntoMath::ScalarForm::variable("base")))),
            vibBindings));
        vibrato->addAuthor(author);
        laws.push_back(vibrato);
    }

    // 4. Acoustic occlusion
    {
        auto occlusion = std::make_shared<Law>("sandbox: acoustics occlusion");
        occlusion->setLawIdentifier("physics-acoustics-occlusion");
        occlusion->setActivation(Law::Activation::WhileTrue);
        occlusion->setScope(Law::Scope::Everyone);
        occlusion->setConditionModel(isSoundEmitter());

        MathBindings occBindings;
        occBindings["c"] = PropertyPath::parse("@world.occlusionToCamera");

        occlusion->setActionModel(ActionNode::map(
            "acoustic.lowpassCutoff",
            OntoMath::Piecewise::continuous(scalarNode(
                OntoMath::ScalarForm::constant(22000.0)
                    .plus(OntoMath::ScalarForm::variable("c", 1.0, -17000.0)))),
            occBindings));
        occlusion->addAuthor(author);
        laws.push_back(occlusion);
    }

    // 5. Acoustic decay (guarded by isSoundEmitter() && time.sinceApplied > 0.5)
    {
        auto decay = std::make_shared<Law>("sandbox: acoustics decay");
        decay->setLawIdentifier("physics-acoustics-decay");
        decay->setActivation(Law::Activation::WhileTrue);
        decay->setScope(Law::Scope::Everyone);

        ConditionNode spent;
        spent.kind = ConditionNode::Kind::Compare;
        spent.path = PropertyPath::parse("time.sinceApplied");
        spent.operand = PropertyValue(0.5);
        spent.op = ConditionNode::Op::Gt;

        ConditionNode decayCond;
        decayCond.kind = ConditionNode::Kind::All;
        decayCond.children.push_back(isSoundEmitter());
        decayCond.children.push_back(spent);
        decay->setConditionModel(decayCond);

        decay->setActionModel(ActionNode::destroy());
        decay->addAuthor(author);
        laws.push_back(decay);
    }

    return laws;
}

std::size_t seedKinematicsLaws(LawManager& manager, Person& author) {
    std::size_t added = 0;
    for (const auto& law : createKinematicsLaws(author)) {
        if (!law || manager.find(law->getIdentifier())) continue;
        manager.add(law);
        ++added;
    }
    return added;
}

std::size_t seedAcousticsLaws(LawManager& manager, Person& author) {
    std::size_t added = 0;
    for (const auto& law : createAcousticsLaws(author)) {
        if (!law || manager.find(law->getIdentifier())) continue;
        manager.add(law);
        if (law->activation() == Law::Activation::OnEvent && !law->ecaLoop().eventType.empty()) {
            manager.bindTrigger(law->getIdentifier(), law->ecaLoop().eventType);
        }
        ++added;
    }
    return added;
}

} // namespace SandboxPhysicsPresets
