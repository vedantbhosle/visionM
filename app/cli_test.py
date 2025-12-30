import argparse
from core.detector import DefectDetector

def main():
    parser = argparse.ArgumentParser(description="CLI test for DefectDetector")
    parser.add_argument("folder", help="Folder containing images")
    parser.add_argument("--port", help="Serial port (optional)", default=None)

    args = parser.parse_args()

    detector = DefectDetector(config_path="config.json")

    detector.start_detection(
        folder_path=args.folder,
        serial_port=args.port
    )

if __name__ == "__main__":
    main()
