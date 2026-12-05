import pytest
from decimal import Decimal
from handler import execute_action, handle_webhook, TaxEngine

def test_calculate_withholding_tax_liability_invariants():
    payload = {
        "gross_transaction_value": 5000.0,
        "tax_regime": "lucro_presumido",
        "iss_rate": 0.05,
        "withholding_enabled": True,
        "split_percentage": 0.85,
        "apply_mdr_deduction": True
    }
    result = execute_action("calculate_withholding_tax_liability", payload, {})
    
    assert result["gross"] == 5000.0
    assert "taxes" in result
    # IRRF 1.5% of 5000 = 75.00
    assert result["taxes"]["IRRF"] == 75.00
    # ISS 5% of 5000 = 250.00
    assert result["taxes"]["ISS"] == 250.00
    # Total: 75(IRRF)+50(CSLL)+32.5(PIS)+150(COFINS)+250(ISS) = 557.50
    assert result["taxes"]["total_withheld"] == 557.50
    assert result["net_taxable"] == 4442.50

def test_execute_compliant_split_settlement_edge_cases():
    # Test with MDR deduction enabled
    payload = {
        "gross_transaction_value": 1000.0,
        "iss_rate": 0.02,
        "split_percentage": 0.90,
        "apply_mdr_deduction": True
    }
    result = execute_action("execute_compliant_split_settlement", payload, {})
    
    assert result["status"] == "PROCESSED_COMPLIANT"
    assert result["mdr_deducted"] == 29.90
    # Net after MDR: 970.10. Taxes: 1.5+1+0.65+3+2 = 8.15% of 970.10 = 79.06
    # Final Net: 970.10 - 79.06 = 891.04
    assert result["split_amount"] == pytest.approx(801.94, abs=0.01)
    assert result["marketplace_fee"] == pytest.approx(89.10, abs=0.01)

def test_handle_webhook_logic():
    # Test PAYMENT_OVERDUE event
    payload = {"value": 1000.0}
    result = handle_webhook("PAYMENT_OVERDUE", payload, {})
    
    assert result["handled"] is True
    assert result["event_type"] == "PAYMENT_OVERDUE"
    assert "fines" in result["data"]
    # Fine 2% = 20.00, Interest 1% pm pro-rata 30 days = 10.00
    assert result["data"]["fines"]["fine"] == 20.00
    assert result["data"]["fines"]["interest"] == 10.00

    # Test order.created event
    order_result = handle_webhook("order.created", {"value": 100.0}, {})
    assert order_result["handled"] is True
    assert "taxes" in order_result["data"]

def test_boundary_and_invalid_values():
    # Zero values
    zero_res = execute_action("calculate_withholding_tax_liability", {"gross_transaction_value": 0}, {})
    assert zero_res["gross"] == 0.0
    assert zero_res["net_taxable"] == 0.0
    
    # Unknown action
    unknown = execute_action("INVALID_ACTION", {}, {})
    assert "error" in unknown
    assert unknown["action"] == "INVALID_ACTION"
    
    # TaxEngine fine calculation boundary
    fines = TaxEngine.calculate_fines(Decimal("100.00"), 0)
    assert fines["fine"] == 2.00
    assert fines["interest"] == 0.00

def test_tax_provision_report_generation():
    result = execute_action("generate_tax_provision_report", {}, {})
    assert "report_id" in result
    assert len(result["report_id"]) == 12
    assert "timestamp" in result