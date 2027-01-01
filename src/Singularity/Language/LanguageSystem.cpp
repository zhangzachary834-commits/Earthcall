#include "Relation/RelationManager.hpp"
#include "Relation/Relation.hpp"
#include "Singularity/Language/LanguageSystem.hpp"
#include "Singularity/Core/EventBus.hpp"
#include "ZonesOfEarth/ZoneManager.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/Universe.hpp"
#include "Singularity/Language/SyntacticParser.hpp"
#include "Singularity/Core/Logger.hpp"
#include <algorithm>
#include <iostream>
#include <cstddef>

extern ZoneManager mgr;

namespace Singularity {
namespace Language {

LanguageSystem& LanguageSystem::instance() {
    static LanguageSystem inst;
    return inst;
}

// A Formation holds its members as raw Singular*, so a Lexeme must be detached
// from every Formation before its last shared_ptr goes away. Detaching only
// from mgr.active() is not enough: a Lexeme instantiated while one Zone was
// active outlives that Zone becoming inactive, and would leave a dangling
// member behind in it.
void LanguageSystem::detachFromAllZones(Lexeme* lexeme) {
    if (!lexeme) return;
    for (auto& z : mgr.zones()) {
        if (z) z->removeFromFormation(lexeme);
    }
    if (ZoneManager* live = ZoneManager::live(); live && live != &mgr) {
        for (auto& z : live->zones()) {
            if (z) z->removeFromFormation(lexeme);
        }
    }
    for (Zone* z : Universe::instance().zones()) {
        if (z) z->removeFromFormation(lexeme);
    }
    Universe::instance().bumpStructuralRevision();
}

void LanguageSystem::rebindSymbolIndex(const std::string& symbol) {
    // The newest surviving same-spelled Lexeme remains the convenience/default
    // binding, matching intern()/resolve() behavior. Semantic identity remains
    // in _idIndex; this index is only a spelling shortcut.
    for (auto it = _lexemes.rbegin(); it != _lexemes.rend(); ++it) {
        if (*it && (*it)->getSymbol() == symbol) {
            _symbolIndex[symbol] = *it;
            return;
        }
    }
    _symbolIndex.erase(symbol);
}

void LanguageSystem::noteSymbolAdded(const std::string& symbol) {
    ++_symbolCounts[symbol];
    // The candidate set changed, so the next ambiguous human-facing lookup
    // deserves a fresh diagnostic listing the identities now in play.
    _reportedAmbiguities.erase(symbol);
}

void LanguageSystem::noteSymbolRemoved(const std::string& symbol) {
    auto it = _symbolCounts.find(symbol);
    if (it != _symbolCounts.end()) {
        if (it->second <= 1) {
            _symbolCounts.erase(it);
        } else {
            --it->second;
        }
    }
    _reportedAmbiguities.erase(symbol);
}

LanguageSystem::LanguageSystem() {
    // Subscribe to Utterance events globally.
    _utteranceSubscription = Core::EventBus::instance().subscribe<Core::Event::Utterance>([this](const Core::Event::Utterance& evt) {
        this->queueUtterance(evt.payload, evt.sourceClient, evt.targetSingularId);
    });
}

// The constructor reached EventBus::instance() first, so the bus outlives this
// static and the revocation below never touches a destroyed bus.
LanguageSystem::~LanguageSystem() {
    Core::EventBus::instance().unsubscribe(_utteranceSubscription);
}

std::shared_ptr<Lexeme> LanguageSystem::resolve(const std::string& symbol) {
    // Terminal and other human-facing channels frequently pass around the
    // stable identifier they just displayed. Treat that as a reference to the
    // existing being, not as a request to mint a new word whose spelling is an
    // identifier. @<exact-id> is accepted as a lightweight explicit-reference
    // spelling for terminal use.
    if (auto exact = findById(symbol)) return exact;
    if (symbol.size() > 1 && symbol.front() == '@') {
        if (auto exact = findById(symbol.substr(1))) return exact;
    }

    if (auto existing = findBySymbol(symbol)) {
        return existing;
    }
    if (symbol == kFoundationSymbol) return foundation();

    if (_lexemes.size() >= 1000) {
        size_t evict = 0;
        if (_lexemes[evict] && _lexemes[evict]->getIdentifier() == kFoundationId) {
            evict = 1;
        }
        if (evict < _lexemes.size()) {
            auto oldest = _lexemes[evict];
            const std::string oldestSymbol = oldest ? oldest->getSymbol() : std::string{};
            if (oldest) {
                RelationManager::forgetTypeLexemeEverywhere(oldest.get());
            }
            detachFromAllZones(oldest.get());
            if (oldest) {
                _idIndex.erase(oldest->getIdentifier());
            }
            if (!oldestSymbol.empty()) {
                auto sit = _symbolIndex.find(oldestSymbol);
                if (sit != _symbolIndex.end() && sit->second == oldest) {
                    _symbolIndex.erase(sit);
                }
                noteSymbolRemoved(oldestSymbol);
            }
            _lexemes.erase(_lexemes.begin() + static_cast<std::ptrdiff_t>(evict));
            if (!oldestSymbol.empty()) rebindSymbolIndex(oldestSymbol);
        }
    }

    // Create a new Lexeme natively in the substrate
    auto lexeme = std::make_shared<Lexeme>(symbol);
    _lexemes.push_back(lexeme);
    _symbolIndex[symbol] = lexeme;
    _idIndex[lexeme->getIdentifier()] = lexeme;
    noteSymbolAdded(symbol);

    return lexeme;
}

std::shared_ptr<Lexeme> LanguageSystem::foundation() {
    if (auto existing = findById(kFoundationId)) return existing;
    auto it = _symbolIndex.find(kFoundationSymbol);
    if (it != _symbolIndex.end()) return it->second;

    auto lexeme = std::make_shared<Lexeme>(kFoundationSymbol, kFoundationId);
    _lexemes.push_back(lexeme);
    _symbolIndex[kFoundationSymbol] = lexeme;
    _idIndex[kFoundationId] = lexeme;
    noteSymbolAdded(kFoundationSymbol);
    return lexeme;
}

std::shared_ptr<Lexeme> LanguageSystem::intern(const std::string& symbol, const std::string& stableId) {
    if (stableId.empty()) return resolve(symbol);
    if (auto existing = findById(stableId)) return existing;

    auto lexeme = std::make_shared<Lexeme>(symbol, stableId);
    retainLexeme(lexeme);
    return lexeme;
}

bool LanguageSystem::retainLexeme(std::shared_ptr<Lexeme> lexeme) {
    if (!lexeme || lexeme->getIdentifier().empty()) return false;
    if (auto existing = findById(lexeme->getIdentifier())) return existing == lexeme;
    _lexemes.push_back(lexeme);
    _symbolIndex[lexeme->getSymbol()] = lexeme;
    _idIndex[lexeme->getIdentifier()] = lexeme;
    noteSymbolAdded(lexeme->getSymbol());
    return true;
}

std::vector<std::shared_ptr<Lexeme>> LanguageSystem::findAllBySymbol(const std::string& symbol) const {
    std::vector<std::shared_ptr<Lexeme>> matches;
    auto countIt = _symbolCounts.find(symbol);
    if (countIt == _symbolCounts.end()) return matches;
    matches.reserve(countIt->second);
    for (const auto& lexeme : _lexemes) {
        if (lexeme && lexeme->getSymbol() == symbol) {
            matches.push_back(lexeme);
        }
    }
    return matches;
}

std::shared_ptr<Lexeme> LanguageSystem::findBySymbol(const std::string& symbol) const {
    // Exact references are intentionally accepted here because existing CLI
    // command roots already call findBySymbol first. This makes the exact path
    // consistent without teaching every command its own identity parser.
    if (auto exact = findById(symbol)) return exact;
    if (symbol.size() > 1 && symbol.front() == '@') {
        if (auto exact = findById(symbol.substr(1))) return exact;
    }

    auto it = _symbolIndex.find(symbol);
    if (it == _symbolIndex.end()) return nullptr;

    // Keep the ordinary unique-word path O(1). Only enumerate identities when
    // multiplicity proves there is something a Person actually needs to choose.
    auto countIt = _symbolCounts.find(symbol);
    if (countIt != _symbolCounts.end() && countIt->second > 1 &&
        _reportedAmbiguities.insert(symbol).second) {
        const auto matches = findAllBySymbol(symbol);
        std::cerr << "[LanguageSystem] Ambiguous Lexeme spelling '" << symbol << "': "
                  << matches.size() << " live beings share this word. Default binding is "
                  << it->second->getIdentifier() << ". Exact identifiers:";
        for (const auto& match : matches) {
            std::cerr << " " << match->getIdentifier();
        }
        std::cerr << ". Use the exact identifier (or @<exact-id>) when identity matters.\n";
    }
    return it->second;
}

std::shared_ptr<Lexeme> LanguageSystem::findById(const std::string& id) const {
    auto it = _idIndex.find(id);
    if (it != _idIndex.end()) {
        return it->second;
    }
    return nullptr;
}

void LanguageSystem::remove(const std::string& symbol) {
    auto lexeme = findBySymbol(symbol);
    if (!lexeme) return;

    // `symbol` may itself be an exact id or @<id>. The spelling index is keyed
    // by the Lexeme's visible symbol, so always update it by the actual being we
    // resolved rather than by the caller's reference token.
    const std::string spelling = lexeme->getSymbol();
    RelationManager::forgetTypeLexemeEverywhere(lexeme.get());
    detachFromAllZones(lexeme.get());

    auto sit = _symbolIndex.find(spelling);
    if (sit != _symbolIndex.end() && sit->second == lexeme) {
        _symbolIndex.erase(sit);
    }
    _idIndex.erase(lexeme->getIdentifier());

    auto vecIt = std::find(_lexemes.begin(), _lexemes.end(), lexeme);
    if (vecIt != _lexemes.end()) {
        _lexemes.erase(vecIt);
    }
    noteSymbolRemoved(spelling);
    rebindSymbolIndex(spelling);
}

void LanguageSystem::tick(float) {
    // 1. Process queued utterances from WebSocket/WebBindings
    std::queue<PendingUtterance> localQueue;
    {
        std::lock_guard<std::mutex> lock(_queueMutex);
        std::swap(localQueue, _utteranceQueue);
    }
    
    while (!localQueue.empty()) {
        const auto& u = localQueue.front();
        std::cout << "[LanguageSystem] Spawning Lexeme for utterance: " << u.payload << std::endl;
        
        // Resolve or spawn the lexeme
        
        Zone& activeZone = mgr.active();
        
        auto parsedRelations = SyntacticParser::parse(u.payload, activeZone);
        
        if (!parsedRelations.empty()) {
            for (const auto& rel : parsedRelations) {
                if (!rel || !rel->hasEndpoints()) continue;
                activeZone.addToFormation(rel->a());
                activeZone.addToFormation(rel->b());

                auto existing = activeZone.formation().relations().getRelationsBetween(*rel->a(), *rel->b());
                bool found = false;
                for (const auto& r : existing) {
                    if (r && r->type == rel->type) {
                        float w = r->getWeight();
                        r->setWeight(std::min(1.0f, w + 0.2f)); // Reinforce existing pathway
                        found = true;
                        std::cout << "[LanguageSystem] Reinforced Graph Edge: [" << rel->aId() << "] -> " << rel->type << " -> [" << rel->bId() << "] (Weight: " << r->getWeight() << ")" << std::endl;
                        break;
                    }
                }

                if (!found) {
                    if (rel->getWeight() < 0.0f) rel->setWeight(0.5f);
                    activeZone.formation().addRelation(rel);
                    std::cout << "[LanguageSystem] New Graph Parse: [" << rel->aId() << "] -> " << rel->type << " -> [" << rel->bId() << "]" << std::endl;
                }
            }
        } else {
            auto lexeme = resolve(u.payload);
            activeZone.addToFormation(lexeme.get());
            
            if (!u.targetSingularId.empty()) {
                Singular* target = activeZone.formation().findMemberByIdentifier(u.targetSingularId);
                if (target) {
                    auto rel = std::make_shared<Relation>("speaks", *target, *lexeme, true);
                    rel->setDynamicProperty("decayRate", 0.02f);
                    activeZone.formation().addRelation(rel);
                    std::cout << "[LanguageSystem] Routed utterance to target Object: " << u.targetSingularId << std::endl;
                }
            }
        }

        ECA::Logger::instance().log(
            ECA::LogCategory::Language,
            "UTTERANCE",
            "Processed utterance '" + u.payload + "' in Zone: " + activeZone.name(),
            nlohmann::json{{"payload", u.payload}, {"zone", activeZone.name()}, {"target", u.targetSingularId}}
        );
        std::cout << "[LanguageSystem] Finished processing utterance '" << u.payload 
                  << "' in Zone: " << activeZone.name() << std::endl;
        
        localQueue.pop();
    }

    // 2. Synaptic Plasticity (Decay semantic weights)
    // Removed. Synaptic Plasticity is now a fully authored OntoMath function
    // running as a Law in the world.
}

void LanguageSystem::queueUtterance(const std::string& payload, const std::string& sourceClient, const std::string& targetSingularId) {
    std::lock_guard<std::mutex> lock(_queueMutex);
    if (_utteranceQueue.size() >= 1000) return;
    if (payload.length() > 1024) return;
    _utteranceQueue.push({payload, sourceClient, targetSingularId});
}

void LanguageSystem::clear() {
    // Detach before dropping the owning references, or every Zone Formation is
    // left pointing at freed Lexemes.
    for (const auto& lexeme : _lexemes) {
        if (lexeme) RelationManager::forgetTypeLexemeEverywhere(lexeme.get());
        detachFromAllZones(lexeme.get());
    }
    _lexemes.clear();
    _symbolIndex.clear();
    _idIndex.clear();
    _symbolCounts.clear();
    _reportedAmbiguities.clear();
}

} // namespace Language
} // namespace Singularity
