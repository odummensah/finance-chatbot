from chatbot import FinanceChatbot
from colorama import init, Fore, Style
import sys

init(autoreset=True)  # Initialize colorama

def print_banner():
    """Display welcome banner"""
    banner = f"""
{Fore.CYAN}{Style.BRIGHT}
╔══════════════════════════════════════════╗
║     FINANCE & ECONOMY AI CHATBOT         ║
║     Your Personal Financial Assistant    ║
╚══════════════════════════════════════════╝
{Style.RESET_ALL}
{Fore.YELLOW}Type 'help' for commands | 'quit' to exit{Style.RESET_ALL}
"""
    print(banner)

def main():
    """Main application loop"""
    chatbot = FinanceChatbot()
    print_banner()
    
    user_id = "user_001"  # Simple user tracking
    
    while True:
        try:
            # Get user input
            user_input = input(f"{Fore.GREEN}You:{Style.RESET_ALL} ").strip()
            
            # Exit conditions
            if user_input.lower() in ['quit', 'exit', 'bye']:
                print(f"{Fore.CYAN}Chatbot: Thank you for using Finance Chatbot! Goodbye! 👋{Style.RESET_ALL}")
                break
            
            # Skip empty input
            if not user_input:
                continue
            
            # Process and display response
            response = chatbot.process_input(user_input, user_id)
            print(f"{Fore.BLUE}Chatbot:{Style.RESET_ALL} {response}")
            print()  # Add spacing
            
        except KeyboardInterrupt:
            print(f"\n{Fore.CYAN}Chatbot: Goodbye! 👋{Style.RESET_ALL}")
            break
        except Exception as e:
            print(f"{Fore.RED}Error: {str(e)}{Style.RESET_ALL}")
            print("Please try again or type 'help' for assistance.\n")

if __name__ == "__main__":
    main()