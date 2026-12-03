import heapq


def simplify(balances):
    for user_id, net in balances.items():
        if isinstance(net, bool) or not isinstance(net, int):
            raise TypeError(
                f"Balance for user {user_id} must be an integer (paise), got {type(net).__name__}"
            )

    total = sum(balances.values())   
    if total != 0:
        raise ValueError(f"Required sum 0, got {total}")
     
    creditors = []   # people who get money back (net > 0)
    debtors = []     # people who owe (net < 0)

    for user_id, net in balances.items():
        if net > 0:
            heapq.heappush(creditors, (-net, user_id))
        elif net < 0:
            heapq.heappush(debtors, (net, user_id))  


    payments = []

    while creditors and debtors:
        neg_credit, creditor_id = heapq.heappop(creditors)
        neg_debt, debtor_id = heapq.heappop(debtors)

        credit = -neg_credit    
        debt = -neg_debt      

        amount = min(debt, credit)
        payments.append({
            "from": debtor_id,     
            "to": creditor_id,
            "amount_paise": amount,
        })

        if credit - amount > 0:
            heapq.heappush(creditors, (-(credit-amount), creditor_id))
        
        if debt - amount > 0:
            heapq.heappush(debtors, (-(debt-amount), debtor_id))


    return payments