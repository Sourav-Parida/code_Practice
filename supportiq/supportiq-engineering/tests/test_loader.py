# file name should be test_ or _test.py
from supportiq.tickets.loader import load_tickets
import pandas as pd
'''
def test_load_tickets():
    tickets = load_tickets("data/tickets.csv")
    assert isinstance(tickets, pd.DataFrame)

def test_sample_data_contains_ticket_id(sample_data):
    assert "ticket_id" in sample_data
    assert sample_data["ticket_id"] == ["tkt-101"]
    assert "customer_id" in sample_data

import pytest

@pytest.fixture
def sample_data():
    return {"ticket_id":[ "tkt-101"], "customer_id": ["cust-501"], 
            "description":["Payment dedecuted but order not not confirmed"], 
            "created_at": ["2023-01-01"], "status": ["open"]}'''

def test_tmp_path(tmp_path):
    print(tmp_path)
    assert tmp_path.exists()
    assert tmp_path.is_dir()
# to check the path , python -m pytest -v -s

def test_create_csv(tmp_path):
    csv_file = tmp_path / "tickets.csv"
    #print(csv_file)
    csv_file.write_text("ticket_id,customer_id,description,created_at,status\n"
                        "tkt-101,cust-501,Payment dedecuted but order not not confirmed,2023-01-01,open\n")
    assert csv_file.exists()
    tickets = load_tickets(csv_file)
    assert isinstance(tickets, pd.DataFrame)
    '''assert len(tickets) == 1
    assert tickets.iloc[0]["ticket_id"] == "tkt-101"'''