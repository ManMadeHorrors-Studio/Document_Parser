from main.main import parsing_start

ARCHIVE_PATH = "../archive/"
OUTPUT_PATH = "../output/"

if __name__ == "__main__":
    print("Started from local")
    documents = parsing_start(
        input_path=ARCHIVE_PATH,
        output_path=OUTPUT_PATH
    )
    print("Ended from local")