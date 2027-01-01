param(
    [ValidateSet("test", "lint", "run")]
    [string]$Task = "test"
)

switch ($Task) {
    "test" { python -m pytest -v }
    "lint" {
        if (Get-Command ruff -ErrorAction SilentlyContinue) {
            ruff check backend
        } else {
            Write-Host "ruff not installed; skipping lint."
        }
    }
    "run"  { uvicorn backend.app.main:app --reload }
}
