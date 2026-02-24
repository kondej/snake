import sys

from dotenv import load_dotenv
load_dotenv()

import ui.game_api as api
from ui.game_ui import GameUI

def main():
    if '-test' in sys.argv:
        print("Running game in test mode...")
        game_ui = GameUI()
        game_ui.run()
    else:
        api.run()

if __name__ == "__main__":
    main()