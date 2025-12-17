import os
import pkgutil
import langchain
import langchain_community

def find_class(package, class_name):
    path = package.__path__
    prefix = package.__name__ + "."
    
    for _, name, is_pkg in pkgutil.walk_packages(path, prefix):
        try:
            module = __import__(name, fromlist=[class_name])
            if hasattr(module, class_name):
                print(f"Found {class_name} in {name}")
        except Exception:
            pass

print("Searching for LLMChain...")
try:
    find_class(langchain, "LLMChain")
except Exception as e:
    print(f"Error searching langchain: {e}")

try:
    find_class(langchain_community, "LLMChain")
except Exception as e:
    print(f"Error searching langchain_community: {e}")
