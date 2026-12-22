# Jar to Vow

Turns the Java in a jar into Vow source.

    vow run jar/main.vow mod.jar folder

The folder gets one `.vow` file for each class, `mod.vow` that ties them
together, and a `README.md` that says how much was converted and what is missing.
A jar with a `main` method can be run: `vow run folder/mod.vow`.

**It does not make a mod that Minecraft can load.** Minecraft and Fabric run Java.

| Converted | Not converted |
|---|---|
| numbers, text, arrays, loops, `switch` | `try` and `catch`, `synchronized`, threads |
| classes, interfaces, enums, statics | lambdas, reflection |
| `Math`, `String` and `StringBuilder` basics, `println` | Minecraft, collections, the rest of Java's library |

A method that needs something from the right side is still translated. It stops at
that point when it runs, and says what is missing. Objects are never freed, a
cast that would fail in Java is not noticed, and `sin` and `cos` can differ from
Java in the last digits.

`python tests/jar.py` runs a Java program as Java and as Vow and compares what
they print. Give it jars or folders to check that their conversions are valid.
