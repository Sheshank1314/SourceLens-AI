import argparse
import sys
from app.pipeline import SourceLensPipeline
from app.formatter import ResponseFormatter
from app.exporter import ReportExporter
from app.logger import get_logger

logger = get_logger("main")

def print_menu():
    print("\n========================================")
    print("             SourceLens AI              ")
    print("  Evidence-Based Research Assistant     ")
    print("========================================")
    print("1. Build Knowledge Base")
    print("2. Ask Question")
    print("3. View Statistics")
    print("4. Exit")
    print("========================================")

def run_interactive(pipeline: SourceLensPipeline):
    while True:
        print_menu()
        choice = input("Select an option (1-4): ").strip()
        
        if choice == '1':
            print("\n[INFO] Starting Knowledge Base Build...")
            pipeline.build_knowledge_base()
            print("\n[SUCCESS] Knowledge base built successfully.")
        
        elif choice == '2':
            if not pipeline.load_knowledge_base():
                print("\n[ERROR] No knowledge base found. Please build it first (Option 1).")
                continue
            question = input("\nEnter your question: ").strip()
            if not question:
                continue
            print(f"\n[SEARCH] Researching: '{question}'")
            print("Please wait...\n")
            answer = pipeline.query(question)
            print(ResponseFormatter.format_console(answer))
            
            export_choice = input("\n[E]xport to Markdown or [Enter] to continue? ").strip().lower()
            if export_choice == 'e':
                filename = ReportExporter.export_markdown(answer)
                if filename:
                    print(f"[SUCCESS] Report exported to {filename}")
            
        elif choice == '3':
            # Suppress standard logs while loading for stats if possible, but load_knowledge_base logs are okay
            pipeline.load_knowledge_base()
            stats = pipeline.get_stats()
            print("\n========================================")
            print("         KNOWLEDGE BASE STATS           ")
            print("========================================")
            for k, v in stats.items():
                print(f"{k.replace('_', ' ').title()}: {v}")
            print("========================================\n")
            
        elif choice == '4':
            print("Exiting SourceLens AI. Goodbye!")
            break
        else:
            print("Invalid choice. Please select 1-4.")

def main():
    parser = argparse.ArgumentParser(
        description="SourceLens AI: Evidence-Based Research Assistant\n"
                    "A tool to retrieve grounded answers from your local documents."
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    subparsers.add_parser("build", help="Ingest documents and build the FAISS vector index.")
    
    ask_parser = subparsers.add_parser("ask", help="Ask a question based on the documents.")
    ask_parser.add_argument("question", type=str, help="The question you want to ask")
    
    subparsers.add_parser("interactive", help="Launch the interactive CLI menu.")

    args = parser.parse_args()
    pipeline = SourceLensPipeline()

    # If no command is provided, launch interactive mode
    if not args.command or args.command == "interactive":
        try:
            run_interactive(pipeline)
        except KeyboardInterrupt:
            print("\nExiting SourceLens AI. Goodbye!")
        sys.exit(0)

    if args.command == "build":
        print("Starting Knowledge Base Build. Check logs for details...")
        pipeline.build_knowledge_base()
        print("\n[SUCCESS] Knowledge base built successfully! You can now use the 'ask' command.")

    elif args.command == "ask":
        if not pipeline.load_knowledge_base():
            print("\n[ERROR] No knowledge base found. Please run 'python main.py build' first.")
            sys.exit(1)
            
        print(f"\n[SEARCH] Researching: '{args.question}'")
        print("Please wait...\n")
        answer = pipeline.query(args.question)
        print(ResponseFormatter.format_console(answer))
        
        filename = ReportExporter.export_markdown(answer)
        if filename:
            print(f"\n[INFO] Report automatically exported to {filename}")

if __name__ == "__main__":
    main()
