#!/usr/bin/env python3
"""
Educational Keylogger System - Main Entry Point
Run with: python main.py --mode console
"""

import argparse
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.keylogger import ConsoleKeylogger, SystemKeylogger


def show_banner():
    """Display educational warning banner"""
    print("=" * 60)
    print("    EDUCATIONAL KEYLOGGER SYSTEM")
    print("    For Learning Purposes Only")
    print("=" * 60)
    print()
    print("⚠️  IMPORTANT LEGAL AND ETHICAL NOTICE:")
    print("  • This software is for EDUCATIONAL PURPOSES ONLY")
    print("  • Only use on systems YOU OWN")
    print("  • Only capture YOUR OWN keystrokes")
    print("  • Unauthorized keylogging is ILLEGAL")
    print("  • All data is ENCRYPTED and stored LOCALLY")
    print()


def get_consent():
    """Require explicit consent before running"""
    print("By proceeding, you confirm:")
    print("  - You own this computer")
    print("  - You will only capture your own keystrokes")
    print("  - You understand this is for educational purposes")
    print()
    
    consent = input("Type 'I AGREE' to continue: ")
    if consent != "I AGREE":
        print("\nConsent not given. Exiting.")
        return False
    return True


def main():
    parser = argparse.ArgumentParser(
        description="Educational Keylogger System"
    )
    parser.add_argument(
        '--mode',
        choices=['console', 'system', 'viewer'],
        default='console',
        help='Operation mode: console, system, or viewer'
    )
    parser.add_argument(
        '--password',
        default='educational_purpose_only',
        help='Password for log encryption'
    )
    parser.add_argument(
        '--log-dir',
        default='./logs',
        help='Directory for encrypted logs'
    )
    
    args = parser.parse_args()
    
    # Launch viewer mode (no consent needed for viewing)
    if args.mode == 'viewer':
        print("Launching Log Viewer...")
        from src.viewer import main as viewer_main
        viewer_main()
        return
    
    # Show warning and get consent
    show_banner()
    if not get_consent():
        sys.exit(1)
    
    print(f"\nStarting {args.mode.upper()} mode keylogger...")
    print(f"Logs saved to: {args.log_dir}")
    print(f"Encryption: AES-128-CBC + HMAC-SHA256")
    print()
    
    # Start appropriate keylogger
    try:
        if args.mode == 'console':
            print("Console Mode - Only captures what you type HERE")
            print("Type 'quit' to stop, 'stats' for statistics\n")
            logger = ConsoleKeylogger(args.log_dir, args.password)
            
        elif args.mode == 'system':
            print("System Mode - Captures ALL keyboard input")
            print("Press ESC to stop\n")
            logger = SystemKeylogger(args.log_dir, args.password)
        
        logger.start_capture()
        
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
    except Exception as e:
        print(f"\nError: {e}")
    finally:
        print("\n" + "=" * 60)
        print("Keylogger session ended.")
        print("Use viewer to see logs: python main.py --mode viewer")
        print("=" * 60)


if __name__ == "__main__":
    main()