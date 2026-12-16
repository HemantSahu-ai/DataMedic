import argparse
from pathlib import Path

from datamedic.analyzer import analyze
from datamedic.cleaner import clean_all
from datamedic.loader import load_data
from datamedic.profiler import print_profile, profile
from datamedic.reporter import save_report
from datamedic.validator import validate


def main():
    parser = argparse.ArgumentParser(description="DataMedic: clean and analyze a dataset")
    parser.add_argument("path", help="path to a CSV / Excel / JSON file")
    args = parser.parse_args()

    # 1. load
    df = load_data(args.path)
    print("\n=== BEFORE ===")
    before = profile(df)
    print_profile(before)

    # 2. clean
    clean_df, log = clean_all(df)
    print("\n=== CLEANING LOG ===")
    for line in log:
        print("-", line)

    # 3. validate the cleaned data
    rules = {"ranges": {"age": (0, 120)}}
    issues = validate(clean_df, rules)
    print("\n=== VALIDATION ===")
    print(issues if issues else "No issues found")

    # 4. profile + analyze
    print("\n=== AFTER ===")
    after = profile(clean_df)
    print_profile(after)
    analysis = analyze(clean_df)
    print("\n=== SUMMARY ===")
    print(analysis["summary"])

    # 5. save results
    Path("data/processed").mkdir(parents=True, exist_ok=True)
    out_file = Path("data/processed") / (Path(args.path).stem + "_clean.csv")
    clean_df.to_csv(out_file, index=False)
    report_path = save_report(before, after, log, analysis)

    print(f"\nSaved cleaned data -> {out_file}")
    print(f"Saved report       -> {report_path}")


if __name__ == "__main__":
    main()
