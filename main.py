from os import name, system

def main():
    while True:
        entered = input('Input: ').strip().lower()
        
        if entered:
            words = [w for w in entered.split() if w]
            
            output = " ".join(word for word in words)
            print('Output: ', output)

if __name__== "__main__":
    system('cls' if name == 'nt' else 'clear')
    main()