"""Launch the reviewed app's documented CLI (companion.cli.main) unchanged.
Loads the reviewed checkout's .env into the process environment via python-dotenv
(the app's own mechanism) without displaying it. Run with python -I."""
import sys
if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv("/home/masha1313/review/codebase-companion/.env", override=False)
    from companion.cli import main
    main(sys.argv[1:])
