import os


def merge_csv_files(input_folder: str, output_file: str):
    """Merge all CSV files in a folder into a single output file."""
    all_files = [f for f in os.listdir(input_folder) if f.endswith(".csv")]

    if not all_files:
        print("Nenhum arquivo CSV encontrado na pasta.")
        return

    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    with open(output_file, "w", encoding="utf-8", newline="\n") as outfile:
        for file in all_files:
            file_path = os.path.join(input_folder, file)
            with open(file_path, "r", encoding="utf-8") as infile:
                for line in infile:
                    cleaned_line = line.strip("\r\n")
                    if cleaned_line:
                        outfile.write(cleaned_line + "\n")

    print(f"Arquivo CSV mesclado salvo como: {output_file}")


if __name__ == "__main__":
    # Standalone usage
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    input_folder = os.path.join(base_dir, "data", "input")
    output_file = os.path.join(base_dir, "data", "output", "merged.csv")
    merge_csv_files(input_folder, output_file)
