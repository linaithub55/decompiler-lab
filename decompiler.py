# Декомпилятор (bin -> asm) для микроконтроллеров архитектуры Intel 8051

# Словарь поддерживаемых команд (Опкод: (Мнемоника, Длина в байтах))
OPCODES = {
    0x00: ("NOP", 1),
    0x02: ("LJMP addr16", 3),
    0x04: ("INC A", 1),
    0x14: ("DEC A", 1),
    0x22: ("RET", 1),
    0x24: ("ADD A, #data", 2),
    0x74: ("MOV A, #data", 2),
    0x80: ("SJMP rel", 2),
    0xE4: ("CLR A", 1),
    0xA3: ("INC DPTR", 1),
    0x73: ("JMP @A+DPTR", 1),
}

# Программная генерация опкодов, зависящих от регистра (Rn от R0 до R7)
for i in range(8):
    OPCODES[0x08 + i] = (f"INC R{i}", 1)       # 08-0F: INC Rn
    OPCODES[0x18 + i] = (f"DEC R{i}", 1)       # 18-1F: DEC Rn
    OPCODES[0x28 + i] = (f"ADD A, R{i}", 1)    # 28-2F: ADD A, Rn
    OPCODES[0xE8 + i] = (f"MOV A, R{i}", 1)    # E8-EF: MOV A, Rn
    OPCODES[0xF8 + i] = (f"MOV R{i}, A", 1)    # F8-FF: MOV Rn, A


def decode_8051(hex_str):
    """
    Принимает строку с HEX-кодом и возвращает список расшифрованных ассемблерных команд.
    """
    hex_str = hex_str.replace(" ", "").upper()
    try:
        bytes_arr = bytes.fromhex(hex_str)
    except ValueError:
        return ["ОШИБКА: Неверный формат шестнадцатеричной строки."]
    
    i = 0
    results = []
    
    while i < len(bytes_arr):
        opcode = bytes_arr[i]
        
        # Ищем опкод в словаре
        if opcode in OPCODES:
            mnemonic, size = OPCODES[opcode]
        else:
            mnemonic, size = "UNKNOWN (Неизвестная команда)", 1
            
        # Проверяем, хватает ли байтов для полной команды
        if size > len(bytes_arr) - i:
            results.append(f"0x{opcode:02X} -> {mnemonic} [ОШИБКА: НЕДОСТАТОЧНО ДАННЫХ]")
            break
            
        # Собираем сырые байты этой команды для вывода (например, E4, или 7455)
        raw_bytes = bytes_arr[i:i+size]
        
        # Для однобайтовых команд в примере из задания формат вывода был "0xE4"
        if size == 1:
            hex_repr = f"0x{opcode:02X}"
        else:
            # Для многобайтовых выведем их подряд, например 0x7455
            hex_repr = "0x" + "".join([f"{b:02X}" for b in raw_bytes])
        
        # Подстановка аргументов для многобайтовых команд
        if size == 2 and "data" in mnemonic:
            mnemonic = mnemonic.replace("data", f"{bytes_arr[i+1]:02X}h")
        elif size == 2 and "rel" in mnemonic:
            mnemonic = mnemonic.replace("rel", f"{bytes_arr[i+1]:02X}h")
        elif size == 3 and "addr16" in mnemonic:
            addr = (bytes_arr[i+1] << 8) | bytes_arr[i+2]
            mnemonic = mnemonic.replace("addr16", f"{addr:04X}h")
            
        results.append(f"{hex_repr} -> {mnemonic}")
        i += size
        
    return results

if __name__ == "__main__":
    print(" Декомпилятор 8051 (bin -> asm)")
    
    test_case = "E4141F"
    print(f"Пример из задания: {test_case}")
    for line in decode_8051(test_case):
        print(line)
    
    print("Пример: 7455 (MOV A, #55h) + E8 (MOV A, R0)")
    for line in decode_8051("7455E8"):
        print(line)
        
    print("Интерактивный режим")
    print("Введите свой HEX-код (или пустую строку для выхода):")
    

    while True:
        try:
            user_input = input(">> ").strip()
            if not user_input:
                break
            
            output = decode_8051(user_input)
            for line in output:
                print(line)
        except EOFError:
            break
        except KeyboardInterrupt:
            break
