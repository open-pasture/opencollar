set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
run_model(){ "${PYTHON:-python3}" -B "$1"; }
run_model stock.py > stock/checks.txt
run_model dual.py > stock/dual.txt
for suite in verify stress acoustic; do run_model stock/review/geometry/$suite.py > stock/review/geometry/$suite.txt; done
run_model stock/review/retention/screen.py > stock/review/retention/results.txt
run_model stock/review/seal/seal.py > stock/review/seal/results.txt
run_model stock/review/power/audit.py > stock/review/power/audit.txt
run_model stock/review/power/guard.py > stock/review/power/guard.txt
run_model stock/review/power/loads.py > stock/review/power/loads.txt
