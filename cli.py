#!/usr/bin/env python3
"""
Kali AI Assistant - CLI Version (No Voice Required)
Run from terminal without microphone
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from assistant import (
    ask_ai, compile_code, run_kali_tool, system_control,
    open_social_media, browser_control, speak
)

def main():
    print("\n" + "="*60)
    print("  🦁 Kali AI Assistant v2.0 - CLI Mode")
    print("="*60)
    print("Type your commands below. Commands:")
    print("  • ai <question>     - Ask AI anything")
    print("  • compile <code>   - Compile code (end with Ctrl+D)")
    print("  • kali <tool>      - Run Kali tool (nmap, metasploit, etc)")
    print("  • social <platform> - Open social media")
    print("  • search <query>   - Search the web")
    print("  • open <site>      - Open a website")
    print("  • system <cmd>     - System control (shutdown, restart)")
    print("  • help             - Show this help")
    print("  • exit             - Quit")
    print("="*60 + "\n")
    
    while True:
        try:
            user_input = input("You> ").strip()
            
            if not user_input:
                continue
            
            cmd = user_input.lower()
            
            # Exit
            if cmd in ["exit", "quit", "bye"]:
                speak("Goodbye!")
                break
            
            # Help
            if cmd == "help":
                print(__doc__)
                continue
            
            # AI Command
            if cmd.startswith("ai "):
                question = user_input[3:]
                speak("Thinking...")
                result = ask_ai(question)
                print(f"AI> {result}")
                continue
            
            # Compile Command
            if cmd.startswith("compile "):
                print("Enter code (Ctrl+D to submit):")
                code = sys.stdin.read()
                # Detect language
                if "def " in code or "print(" in code:
                    lang = "python"
                elif "void main" in code:
                    lang = "c"
                elif "class " in code:
                    lang = "java"
                else:
                    lang = "python"
                result = compile_code(code, lang)
                print(f"Result> {result}")
                continue
            
            # Kali Tool
            if cmd.startswith("kali "):
                tool = user_input[5:]
                result = run_kali_tool(tool)
                print(f"Kali> {result}")
                continue
            
            # Social Media
            if cmd.startswith("social "):
                platform = user_input[7:]
                result = open_social_media(platform)
                print(f"Social> {result}")
                continue
            
            # Search
            if cmd.startswith("search "):
                query = user_input[7:]
                result = browser_control(f"search {query}")
                print(f"Browser> {result}")
                continue
            
            # Open
            if cmd.startswith("open "):
                site = user_input[5:]
                result = browser_control(f"open {site}")
                print(f"Browser> {result}")
                continue
            
            # System
            if cmd.startswith("system "):
                sys_cmd = user_input[7:]
                result = system_control(sys_cmd)
                print(f"System> {result}")
                continue
            
            # Default - Ask AI
            speak("Thinking...")
            result = ask_ai(user_input)
            print(f"AI> {result}")
            
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    main()