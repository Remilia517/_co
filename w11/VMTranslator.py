
import sys
import os


class Parser:
    def __init__(self, filename):
        self.commands = []
        with open(filename, "r", encoding="utf-8") as f:
            for line in f:
                line = line.split("//")[0].strip()
                if line:
                    self.commands.append(line.split())

    def has_more_commands(self):
        return len(self.commands) > 0

    def command_type(self, command):
        if command in ("add", "sub", "neg", "eq", "gt", "lt",
                       "and", "or", "not"):
            return "C_ARITHMETIC"
        if command in ("push", "pop"):
            return "C_PUSH" if command == "push" else "C_POP"
        if command in ("label", "goto", "if-goto"):
            return {
                "label": "C_LABEL",
                "goto": "C_GOTO",
                "if-goto": "C_IF"
            }[command]
        if command == "function":
            return "C_FUNCTION"
        if command == "call":
            return "C_CALL"
        if command == "return":
            return "C_RETURN"
        raise ValueError("Unknown command: " + command)

    def arg1(self, parts):
        if parts[0] == "return":
            raise ValueError("return has no arg1")
        return parts[0] if parts[0] in (
            "add", "sub", "neg", "eq", "gt", "lt",
            "and", "or", "not"
        ) else parts[1]

    def arg2(self, parts):
        if len(parts) < 3:
            raise ValueError("Missing argument: " + " ".join(parts))
        return int(parts[2])


class CodeWriter:
    def __init__(self, output_file):
        self.output = open(output_file, "w", encoding="utf-8")
        self.file_name = ""
        self.function_name = ""
        self.label_count = 0

    def emit(self, code):
        self.output.write(code + "\n")

    def set_file_name(self, filename):
        self.file_name = os.path.splitext(
            os.path.basename(filename)
        )[0]

    def unique_label(self, prefix):
        label = prefix + str(self.label_count)
        self.label_count += 1
        return label

    def write_init(self):
        self.emit("@256")
        self.emit("D=A")
        self.emit("@SP")
        self.emit("M=D")
        self.write_call("Sys.init", 0)

    def write_arithmetic(self, command):
        if command in ("neg", "not"):
            self.emit("@SP")
            self.emit("A=M-1")
            self.emit("M=-M" if command == "neg" else "M=!M")
            return

        self.emit("@SP")
        self.emit("AM=M-1")
        self.emit("D=M")
        self.emit("A=A-1")

        operations = {
            "add": "M=M+D",
            "sub": "M=M-D",
            "and": "M=M&D",
            "or": "M=M|D"
        }

        if command in operations:
            self.emit(operations[command])
            return

        true_label = self.unique_label("TRUE")
        end_label = self.unique_label("END")

        self.emit("D=M-D")
        jump = {
            "eq": "JEQ",
            "gt": "JGT",
            "lt": "JLT"
        }[command]

        self.emit("@" + true_label)
        self.emit("D;" + jump)
        self.emit("@SP")
        self.emit("A=M-1")
        self.emit("M=0")
        self.emit("@" + end_label)
        self.emit("0;JMP")
        self.emit("(" + true_label + ")")
        self.emit("@SP")
        self.emit("A=M-1")
        self.emit("M=-1")
        self.emit("(" + end_label + ")")

    def write_push(self, segment, index):
        if segment == "constant":
            self.emit("@" + str(index))
            self.emit("D=A")

        elif segment in ("local", "argument", "this", "that"):
            base = {
                "local": "LCL",
                "argument": "ARG",
                "this": "THIS",
                "that": "THAT"
            }[segment]
            self.emit("@" + str(index))
            self.emit("D=A")
            self.emit("@" + base)
            self.emit("A=D+M")
            self.emit("D=M")

        elif segment == "temp":
            self.emit("@" + str(5 + index))
            self.emit("D=M")

        elif segment == "pointer":
            self.emit("@THIS" if index == 0 else "@THAT")
            self.emit("D=M")

        elif segment == "static":
            self.emit("@" + self.file_name + "." + str(index))
            self.emit("D=M")

        self.emit("@SP")
        self.emit("A=M")
        self.emit("M=D")
        self.emit("@SP")
        self.emit("M=M+1")

    def write_pop(self, segment, index):
        if segment in ("local", "argument", "this", "that"):
            base = {
                "local": "LCL",
                "argument": "ARG",
                "this": "THIS",
                "that": "THAT"
            }[segment]

            self.emit("@" + str(index))
            self.emit("D=A")
            self.emit("@" + base)
            self.emit("D=D+M")
            self.emit("@R13")
            self.emit("M=D")

        elif segment == "temp":
            self.emit("@" + str(5 + index))
            self.emit("D=A")
            self.emit("@R13")
            self.emit("M=D")

        elif segment == "pointer":
            self.emit("@THIS" if index == 0 else "@THAT")
            self.emit("D=A")
            self.emit("@R13")
            self.emit("M=D")

        elif segment == "static":
            self.emit("@" + self.file_name + "." + str(index))
            self.emit("D=A")
            self.emit("@R13")
            self.emit("M=D")

        else:
            raise ValueError("Invalid pop segment: " + segment)

        self.emit("@SP")
        self.emit("AM=M-1")
        self.emit("D=M")
        self.emit("@R13")
        self.emit("A=M")
        self.emit("M=D")

    def write_label(self, label):
        self.emit("(" + self.scoped_label(label) + ")")

    def scoped_label(self, label):
        if self.function_name:
            return self.function_name + "$" + label
        return self.file_name + "$" + label

    def write_goto(self, label):
        self.emit("@" + self.scoped_label(label))
        self.emit("0;JMP")

    def write_if(self, label):
        self.emit("@SP")
        self.emit("AM=M-1")
        self.emit("D=M")
        self.emit("@" + self.scoped_label(label))
        self.emit("D;JNE")

    def write_function(self, name, num_locals):
        self.function_name = name
        self.emit("(" + name + ")")
        for _ in range(num_locals):
            self.write_push("constant", 0)

    def write_call(self, name, num_args):
        return_label = self.unique_label("RETURN")

        self.emit("@" + return_label)
        self.emit("D=A")
        self.push_d()

        for segment in ("LCL", "ARG", "THIS", "THAT"):
            self.emit("@" + segment)
            self.emit("D=M")
            self.push_d()

        self.emit("@SP")
        self.emit("D=M")
        self.emit("@" + str(num_args + 5))
        self.emit("D=D-A")
        self.emit("@ARG")
        self.emit("M=D")

        self.emit("@SP")
        self.emit("D=M")
        self.emit("@LCL")
        self.emit("M=D")

        self.emit("@" + name)
        self.emit("0;JMP")
        self.emit("(" + return_label + ")")

    def push_d(self):
        self.emit("@SP")
        self.emit("A=M")
        self.emit("M=D")
        self.emit("@SP")
        self.emit("M=M+1")

    def write_return(self):
        # FRAME = LCL
        self.emit("@LCL")
        self.emit("D=M")
        self.emit("@R13")
        self.emit("M=D")

        # RET = *(FRAME - 5)
        self.emit("@5")
        self.emit("A=D-A")
        self.emit("D=M")
        self.emit("@R14")
        self.emit("M=D")

        # *ARG = pop()
        self.emit("@SP")
        self.emit("AM=M-1")
        self.emit("D=M")
        self.emit("@ARG")
        self.emit("A=M")
        self.emit("M=D")

        # SP = ARG + 1
        self.emit("@ARG")
        self.emit("D=M+1")
        self.emit("@SP")
        self.emit("M=D")

        # Restore THAT, THIS, ARG, LCL
        for segment in ("THAT", "THIS", "ARG", "LCL"):
            self.emit("@R13")
            self.emit("AM=M-1")
            self.emit("D=M")
            self.emit("@" + segment)
            self.emit("M=D")

        # goto RET
        self.emit("@R14")
        self.emit("A=M")
        self.emit("0;JMP")

    def close(self):
        self.output.close()


def translate_file(filename, writer):
    parser = Parser(filename)
    writer.set_file_name(filename)

    for parts in parser.commands:
        command = parts[0]
        ctype = parser.command_type(command)

        if ctype == "C_ARITHMETIC":
            writer.write_arithmetic(command)

        elif ctype == "C_PUSH":
            writer.write_push(parts[1], parser.arg2(parts))

        elif ctype == "C_POP":
            writer.write_pop(parts[1], parser.arg2(parts))

        elif ctype == "C_LABEL":
            writer.write_label(parts[1])

        elif ctype == "C_GOTO":
            writer.write_goto(parts[1])

        elif ctype == "C_IF":
            writer.write_if(parts[1])

        elif ctype == "C_FUNCTION":
            writer.write_function(parts[1], parser.arg2(parts))

        elif ctype == "C_CALL":
            writer.write_call(parts[1], parser.arg2(parts))

        elif ctype == "C_RETURN":
            writer.write_return()


def main():
    if len(sys.argv) != 2:
        print("Usage: python VMTranslator.py <file.vm or directory>")
        return

    path = os.path.abspath(sys.argv[1])

    if os.path.isdir(path):
        vm_files = sorted(
            os.path.join(path, f)
            for f in os.listdir(path)
            if f.endswith(".vm")
        )
        output_file = os.path.join(
            path, os.path.basename(path) + ".asm"
        )
        bootstrap = True

    elif os.path.isfile(path) and path.endswith(".vm"):
        vm_files = [path]
        output_file = os.path.splitext(path)[0] + ".asm"
        bootstrap = False

    else:
        print("Invalid input path.")
        return

    if not vm_files:
        print("No .vm files found.")
        return

    writer = CodeWriter(output_file)

    try:
        if bootstrap:
            writer.write_init()

        for filename in vm_files:
            translate_file(filename, writer)

    finally:
        writer.close()

    print("Translation completed:", output_file)


if __name__ == "__main__":
    main()
