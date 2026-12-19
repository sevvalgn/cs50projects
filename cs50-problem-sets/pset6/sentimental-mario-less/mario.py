while True:
    h = input("Height: ")
    if h.isnumeric(): # is it a number?
        h = int(h)
        if h > 0 and h < 9:
            break
        else:
            print("Invalid input")
    else:
        print("Please provide a number.")

space = h - 1
square = 1
while square <= h:
    print((" " * space) + ("#" * square))
    space -= 1
    square += 1
