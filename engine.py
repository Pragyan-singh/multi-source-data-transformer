from typing import List, Dict
from models import CanonicalCandidateProfile

class ProfileMergeEngine:
    
    def __init__(self):
        self.master_registry: Dict[str, CanonicalCandidateProfile] = {}

    def add_profiles(self, profiles: List[CanonicalCandidateProfile]):
       
        for incoming in profiles:
            c_id = incoming.candidate_id
            
            if c_id not in self.master_registry:
                print(f"[Engine] Registering brand new ID: {c_id} via {incoming.raw_source_log}")
                self.master_registry[c_id] = incoming
            else:
                existing = self.master_registry[c_id]
                self.master_registry[c_id] = self._merge_two_profiles(existing, incoming)

    def _merge_two_profiles(
        self, base: CanonicalCandidateProfile, incoming: CanonicalCandidateProfile
    ) -> CanonicalCandidateProfile:
        
        if incoming.full_name.provenance.confidence > base.full_name.provenance.confidence:
            merged_name = incoming.full_name
        else:
            merged_name = base.full_name

        merged_emails = sorted(list(set(list(base.emails) + list(incoming.emails))))
        merged_phones = sorted(list(set(list(base.phones) + list(incoming.phones))))
        merged_skills = sorted(list(set(list(base.skills) + list(incoming.skills))))

        print(f"[Engine] Merging collision for ID {base.candidate_id}:")
        print(f"  └─ Base Skills: {base.skills}")
        print(f"  └─ Incoming Skills: {incoming.skills}")
        print(f"  └─ Resulting Skills: {merged_skills}")

        merged_location = incoming.location if incoming.location else base.location
        merged_headline = incoming.headline if incoming.headline else base.headline
        
        max_confidence = max(base.overall_confidence, incoming.overall_confidence)
        updated_sources = sorted(list(set(base.raw_source_log + incoming.raw_source_log)))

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
        return list(self.master_registry.values())
