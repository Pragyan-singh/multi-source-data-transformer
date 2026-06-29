import os
import json
import argparse
from parsers import parse_recruiter_csv, parse_ats_json
from engine import ProfileMergeEngine
from transformer import ConfigTransformer

def main():
    parser = argparse.ArgumentParser(
        description="Deterministic Multi-Source Candidate Data Transformer Pipeline Engine."
    )
    parser.add_argument(
        "--input-dir", required=True, help="Path to directory containing raw data sources."
    )
    parser.add_argument(
        "--config", required=True, help="Path to runtime JSON configuration schema file."
    )
    parser.add_argument(
        "--output", required=True, help="Path to save the transformed canonical output JSON JSON."
    )

    args = parser.parse_args()

    # Initialize Engine
    engine = ProfileMergeEngine()

    # 1. Ingestion Phase - Scan the entire folder for files matching target schemas
    if not os.path.exists(args.input_dir):
        print(f"[-] Error: Input directory '{args.input_dir}' does not exist.")
        return

    print("[+] Scanning input directory for pipeline data...")
    for file_name in os.listdir(args.input_dir):
        file_path = os.path.join(args.input_dir, file_name)
        
        if file_name.endswith(".csv"):
            print(f" |-> Ingesting structured source: {file_name}")
            profiles = parse_recruiter_csv(file_path)
            engine.add_profiles(profiles)
            
        elif file_name.endswith(".json") and file_name != os.path.basename(args.config):
            print(f" |-> Ingesting semi-structured/unstructured source: {file_name}")
            profiles = parse_ats_json(file_path)
            engine.add_profiles(profiles)

    # Fetch deduplicated unified identities
    unified_profiles = engine.get_all_profiles()
    print(f"[+] Entity resolution complete. Compiled {len(unified_profiles)} unique candidate identities.")

    # 2. Dynamic Transformation Layer Configuration Loading
    with open(args.config, "r", encoding="utf-8") as f:
        runtime_config = json.load(f)

    # 3. Projection Phase
    transformer = ConfigTransformer()
    final_output_payload = []

    for profile in unified_profiles:
        try:
            reshaped_record = transformer.transform(profile, runtime_config)
            final_output_payload.append(reshaped_record)
        except ValueError as e:
            print(f"[-] Skipping entry due to projection constraint error: {e}")

    # 4. Save Final Deterministic Result
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(final_output_payload, f, indent=2)

    print(f"[+] Execution successful. Transformed golden data written directly to: {args.output}")

if __name__ == "__main__":
    main()
