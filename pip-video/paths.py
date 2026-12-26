"""Where the project lives, wherever the repository was cloned. TMP holds throwaway test pictures and is not saved in git."""
import os
ROOT=os.path.dirname(os.path.abspath(__file__)); TMP=ROOT+'/_tmp'; os.makedirs(TMP,exist_ok=True)
