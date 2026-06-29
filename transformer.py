from typing import Dict, Any, List
from models import CanonicalCandidateProfile

class ConfigTransformer:
    """
    Dynamically reshapes a CanonicalCandidateProfile into a custom output schema
    based on a runtime JSON configuration map.
    """

    @staticmethod
    def get_nested_value(obj: Any, path: str) -> Any:
        """
        Safely extracts nested field data using dot notation or dictionary selectors.
        e.g., "full_name.value" or "location.country"
        """
        if path == "full_name":
            return getattr(obj, "full_name").value
            
        parts = path.replace("[]", "").split(".")
        current = obj
        
        for part in parts:
            if current is None:
                return None
            if isinstance(current, dict):
                current = current.get(part)
            elif hasattr(current, part):
                current = getattr(current, part)
            else:
                return None
                
        # Flatten array for the singular primary_email layout mapping
        if isinstance(current, list) and len(current) > 0 and path == "emails":
            return current[0]
            
        return current

    def transform(self, profile: CanonicalCandidateProfile, config: Dict[str, Any]) -> Dict[str, Any]:
        output_record = {}
        fields_config: List[Dict[str, Any]] = config.get("fields", [])
        on_missing_global = config.get("on_missing", "null")
        include_confidence = config.get("include_confidence", True)

        for field in fields_config:
            target_key = field.get("path")
            source_path = field.get("from")
            is_required = field.get("required", False)

            value = self.get_nested_value(profile, source_path)

            if value is None or (isinstance(value, list) and len(value) == 0):
                if is_required:
                    raise ValueError(f"CRITICAL: Required field target '{target_key}' is missing.")
                
                if on_missing_global == "omit":
                    continue
                elif on_missing_global == "error":
                    raise ValueError(f"Transformation halted: Field '{target_key}' is empty.")
                else:
                    output_record[target_key] = None
                    continue

            output_record[target_key] = value

        if include_confidence:
            output_record["system_confidence_score"] = profile.overall_confidence

        return output_record
