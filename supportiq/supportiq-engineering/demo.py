from supportiq.tickets.loader import load_tickets
import logging

#logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logging.basicConfig(level=logging.DEBUG, format="%(asctime)s - %(levelname)s - %(message)s")
tickets = load_tickets("data/tickets.csv")
print(tickets.head())
print(tickets.columns.tolist())
print(tickets.shape)