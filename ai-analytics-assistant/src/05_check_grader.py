from grader import grade
from test_set import TEST_SET

# Test 1: gold SQL graded against itself must score 31/31
correct = sum(grade(sql, sql)[0] for _, _, sql in TEST_SET)
print(f"Gold vs gold: {correct}/{len(TEST_SET)} (expected {len(TEST_SET)})")

# Test 2: the judge must reject bad answers
gold = TEST_SET[0][2]   # How many orders are there?
print("Wrong answer :", grade("SELECT COUNT(*) FROM customers WHERE customer_state='SP'", gold))
print("Broken SQL   :", grade("SELEC COUNT(*) FROM orders", gold))
print("Equivalent   :", grade("SELECT COUNT(order_id) FROM orders", gold))