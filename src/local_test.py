from main import parsing_start, Knowledge

ARCHIVE_PATH = "../archive/"
OUTPUT_PATH = "../output/"

if __name__ == "__main__":
    print("Started from local")

    #Uncomment this to test the parsing
    #documents = parsing_start(input_path=ARCHIVE_PATH, output_path=OUTPUT_PATH)

    knowledge_base = Knowledge(
        input_path=ARCHIVE_PATH,
        output_path=OUTPUT_PATH
    )

    # List all documents
    print("\n--- DOCUMENTS ---")

    documents = knowledge_base.list_documents()

    for document in documents:
        print(
            f"{document.index} - "
            f"{document.title} "
            f"({document.file_format})"
        )

    # Search documents
    print("\n--- SEARCH ---")

    results = knowledge_base.search(
        keyword="Gandalf",
        search_in="all"
    )

    for document in results:
        print(f"{document.index} - {document.title}")

    # Filter by format
    print("\n--- FILTER BY FORMAT ---")

    markdown_documents = knowledge_base.filter_by_format("md")

    for document in markdown_documents:
        print(f"{document.index} - {document.title}")

    # Statistics
    print("\n--- STATISTICS ---")

    print(knowledge_base.get_statistics())

    print(f"\nLoaded documents: {len(documents)}")


    print("Ended from local")



