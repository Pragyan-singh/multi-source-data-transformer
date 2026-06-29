from typing import List, Dict
from models import CanonicalCandidateProfile

class ProfileMergeEngine:
    """
    Manages entity resolution and processes deterministic merge logic
    across deduplicated candidate data profiles.
    """
    
    def __init__(self):
        # Master repository: Maps candidate_id -> CanonicalCandidateProfile
        self.master_registry: Dict[str, CanonicalCandidateProfile] = {}

    def add_profiles(self, profiles: List[CanonicalCandidateProfile]):
        """Ingests a collection of records and resolves conflicts in real-time."""
        for incoming in profiles:
            c_id = incoming.candidate_id
            
            if c_id not in self.master_registry:
                # Fresh entry, store cleanly
                print(f"[Engine] Registering brand new ID: {c_id} via {incoming.raw_source_log}")
                self.master_registry[c_id] = incoming
            else:
                # Record collision detected! Execute deterministic merge
                existing = self.master_registry[c_id]
                self.master_registry[c_id] = self._merge_two_profiles(existing, incoming)

    def _merge_two_profiles(
        self, base: CanonicalCandidateProfile, incoming: CanonicalCandidateProfile
    ) -> CanonicalCandidateProfile:
        """Deterministically merges an incoming profile into an existing base profile."""
        
        # 1. Resolve High-Stakes Strings via Source Confidence Tie-Breaking
        if incoming.full_name.provenance.confidence > base.full_name.provenance.confidence:
            merged_name = incoming.full_name
        else:
            merged_name = base.full_name

        # 2. Additive Aggregation for Array/Set Fields (Deduplicated)
        merged_emails = sorted(list(set(list(base.emails) + list(incoming.emails))))
        merged_phones = sorted(list(set(list(base.phones) + list(incoming.phones))))
        merged_skills = sorted(list(set(list(base.skills) + list(incoming.skills))))

        # Debug printout to watch the merge operation happen live in the console
        print(f"[Engine] Merging collision for ID {base.candidate_id}:")
        print(f"  └─ Base Skills: {base.skills}")
        print(f"  └─ Incoming Skills: {incoming.skills}")
        print(f"  └─ Resulting Skills: {merged_skills}")

        # 3. Graceful Preservation for Optional Objects (Don't overwrite with None)
        merged_location = incoming.location if incoming.location else base.location
        merged_headline = incoming.headline if incoming.headline else base.headline
        
        # 4. Synthesize Combined Metrics
        max_confidence = max(base.overall_confidence, incoming.overall_confidence)
        updated_sources = sorted(list(set(base.raw_source_log + incoming.raw_source_log)))

        # Return a completely new unified record
        return CanonicalCandidateProfile(
            candidate_id=base.candidate_id,
            full_name=merged_name,
            emails=merged_emails,
            phones=merged_phones,
            location=merged_location,
            headline=merged_headline,
            skills=merged_skills,
            experience=base.experience if base.experience else incoming.experience,
            education=base.education if base.education else incoming.education,
            overall_confidence=max_confidence,
            raw_source_log=updated_sources
        )

    def get_all_profiles(self) -> List[CanonicalCandidateProfile]:
        """Returns the fully aggregated, resolved candidate list."""
        return list(self.master_registry.values())
