while True:
    try:
        change = float(input("Change: "))
        if change > 0.00:
            # python needs round while multiplying float numbers by 10(and its multiples) numbers
            change = round(change * 100)
            break
    except ValueError:
        print("Invalid Input")
count = 0
while True:
    if change >= 25:
        count += 1
        change = change - 25
        continue
    elif change >= 10:
        count += 1
        change = change - 10
        continue
    elif change >= 5:
        count += 1
        change = change - 5
        continue
    elif change >= 1:
        count += 1
        change = change - 1
        continue
    else:
        break

print(count)
