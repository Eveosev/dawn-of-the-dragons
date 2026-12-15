set -e
SEED=1287 VODIR=alt2 ../voice/bin/python -u speech.py 21 22 27 32 34 45 47
SEED=1506 VODIR=alt3 SECOND=1 ../voice/bin/python -u speech.py 21 32 38 45 47
