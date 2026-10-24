from pathlib import Path

from src.reporting.cleaning import (
    clean_customers,
    clean_payments,
    clean_sales,
)
from src.reporting.contracts import (
    CUSTOMERS_CONTRACT,
    PAYMENTS_CONTRACT,
    SALES_CONTRACT,
)
from src.reporting.ingestion import load_data
from src.reporting.kpis import calculate_kpis
from src.reporting.reconciliation import (
    find_unmatched_payments,
    reconcile_sales_and_payments,
)
from src.reporting.reporting import generate_excel_report
from src.reporting.validation import validate_dataframe


def run_pipeline(
    data_dir: Path,
    output_path: Path,
) -> dict:
    """Run the complete client reporting pipeline."""

    # 1. Load raw data.
    data = load_data(data_dir)

    # 2. Clean and normalize data.
    sales = clean_sales(data["sales"])
    payments = clean_payments(data["payments"])
    customers = clean_customers(data["customers"])

    # 3. Validate datasets.
    validation_results = {
        "sales": validate_dataframe(
            sales,
            SALES_CONTRACT,
        ),
        "payments": validate_dataframe(
            payments,
            PAYMENTS_CONTRACT,
        ),
        "customers": validate_dataframe(
            customers,
            CUSTOMERS_CONTRACT,
        ),
    }

    # Stop if any dataset is invalid.
    invalid_datasets = [
        name
        for name, result in validation_results.items()
        if not result["valid"]
    ]

    if invalid_datasets:
        raise ValueError(
            f"Validation failed for: {invalid_datasets}"
        )

    # 4. Reconcile sales and payments.
    reconciled = reconcile_sales_and_payments(
        sales,
        payments,
    )

    unmatched_payments = find_unmatched_payments(
        sales,
        payments,
    )

    # 5. Calculate business KPIs.
    kpis = calculate_kpis(
        sales,
        reconciled,
    )

    # 6. Generate client report.
    generate_excel_report(
        kpis,
        reconciled,
        output_path,
    )

    return {
        "validation": validation_results,
        "reconciled": reconciled,
        "unmatched_payments": unmatched_payments,
        "kpis": kpis,
        "report_path": output_path,
    }

if __name__ == "__main__":
    run_pipeline(
        data_dir=Path("data/raw"),
        output_path=Path("data/processed/client_report.xlsx"),
    )