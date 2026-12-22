import java.util.function.IntUnaryOperator;

/** Converted to Vow by tests/jar.py, then compared with what Java prints. */
public class Main {
    static final int LIMIT = 1000;
    static final String NAME = "Vow \"{x}\" \\ \n é 😀";
    static final double TINY = 1e-300;
    static int counter = 5;
    static long big = Long.MIN_VALUE;
    static double[] table = new double[8];
    static { for (int i = 0; i < table.length; i++) table[i] = i * 0.1; }

    interface Shape { double area(); default String label() { return "shape " + area(); } }
    static abstract class Base implements Shape {
        protected int id; private static int next = 1;
        Base() { id = next++; }
        int twice() { return id * 2; }
        public String toString2() { return "#" + id + " " + label(); }
    }
    static class Circle extends Base { final float r; Circle(float r) { this.r = r; } public double area() { return Math.PI * r * r; } }
    static class Square extends Base {
        final double s; Square(double s) { super(); this.s = s; }
        public double area() { return s * s; }
        @Override public String label() { return "square of " + s; }
        @Override int twice() { return super.twice() + 100; }
    }
    enum Color { RED, GREEN, BLUE; Color next() { return values()[(ordinal() + 1) % values().length]; } }
    static class Node { int v; Node left, right; Node(int v) { this.v = v; } }

    static Node insert(Node n, int v) {
        if (n == null) return new Node(v);
        if (v < n.v) n.left = insert(n.left, v); else n.right = insert(n.right, v);
        return n;
    }
    static int sum(Node n) { return n == null ? 0 : n.v + sum(n.left) + sum(n.right); }
    static int depth(Node n) { return n == null ? 0 : 1 + Math.max(depth(n.left), depth(n.right)); }

    static int primes(int n) {
        boolean[] no = new boolean[n + 1]; int c = 0;
        for (int i = 2; i <= n; i++) { if (no[i]) continue; c++; for (long j = (long) i * i; j <= n; j += i) no[(int) j] = true; }
        return c;
    }
    static int pick(int x) {
        switch (x) { case 1: return 10; case 2: case 3: return 20; case 4: x += 5; break; case -1000: return -7; case 99999: return 7; default: return x * 2; }
        return x;
    }
    static int dense(int x) { switch (x) { case 0: return 5; case 1: x = 9; case 2: return x; case 3: return 1; } return -1; }
    static long mix(long s) { s ^= s << 13; s ^= s >>> 7; s ^= s << 17; return s; }
    static void sort(int[] a, int lo, int hi) {
        if (lo >= hi) return;
        int p = a[(lo + hi) >>> 1], i = lo, j = hi;
        while (i <= j) { while (a[i] < p) i++; while (a[j] > p) j--; if (i <= j) { int t = a[i]; a[i++] = a[j]; a[j--] = t; } }
        sort(a, lo, j); sort(a, i, hi);
    }
    static int hash(String s) { int h = 7; for (int i = 0; i < s.length(); i++) h = h * 131 + s.charAt(i); return h; }
    static double wave(double x) { return Math.sqrt(Math.abs(Math.sin(x) * Math.cos(x / 3))) + Math.pow(x, 1.5) % 7; }
    /** Uses a lambda, so only part of it can be Vow. */
    static int outside(int x) { IntUnaryOperator f = y -> y + 1; return f.applyAsInt(x); }

    public static void main(String[] args) {
        System.out.println(NAME + LIMIT);
        System.out.println(NAME.length() + " " + NAME.hashCode() + " " + hash(NAME));
        int m = Integer.MAX_VALUE; m++; System.out.println(m + " " + (m - 1) + " " + -m + " " + m / -1 + " " + m % -1 + " " + m * 31);
        System.out.println(big + " " + (big - 1) + " " + big / -1 + " " + -big + " " + big * 3 + " " + (big >>> 3) + " " + (big >> 3));
        System.out.println((7 / -2) + " " + (7 % -2) + " " + (-7 >> 1) + " " + (-7 >>> 28) + " " + (1 << 33) + " " + (1L << 33) + " " + (-1 >>> 1) + " " + (~5 & 0xff ^ 3 | 64));
        System.out.println((byte) 200 + " " + (short) 70000 + " " + (char) 66 + " " + (int) 'z' + " " + (int) 3.99e10 + " " + (long) -2.7 + " " + (int) Double.NaN + " " + (int) 1e5f + " " + (long) 1e19);
        double[] ds = { 0, -0.0, 1, 0.1, 1.0 / 3, 100, 1e7, 9999999, 12345678.9, 1e-3, 9.99e-4, 1e21, 1.5e-10, Double.MAX_VALUE, Double.MIN_VALUE, TINY, 0.0 / 0, 1 / 0.0, -1 / 0.0, -123.456, 123456.789e3 };
        for (double d : ds) System.out.println(d);
        float f = 0.1f + 0.2f; System.out.println((double) f + " " + (double) (f * 3.3f / 7) + " " + (double) (float) 1e-42 + " " + (f > 0.3 ? "over" : "under") + " " + (Double.NaN < 1) + (Double.NaN >= 1) + (ds[16] != ds[16]));
        Shape[] shapes = { new Circle(1.5f), new Square(2.5), new Circle(2) };
        double total = 0; for (Shape s : shapes) { total += s.area(); System.out.println(s.label()); }
        System.out.println(total + " " + ((Base) shapes[1]).twice() + " " + ((Base) shapes[2]).twice() + " " + ((Base) shapes[2]).toString2() + " " + (shapes[0] instanceof Square) + (shapes[1] instanceof Base));
        Color c = Color.BLUE; for (int i = 0; i < 4; i++) { System.out.println(c.name() + c.ordinal()); c = c.next(); }
        Node root = null; long seed = 42; for (int i = 0; i < 2000; i++) { seed = mix(seed); root = insert(root, (int) (seed % 1000)); }
        System.out.println(sum(root) + " " + depth(root) + " " + seed);
        System.out.println(primes(200000));
        for (int x : new int[] { 1, 2, 3, 4, 5, -1000, 99999 }) System.out.println(pick(x) + " " + dense(x));
        int[] a = new int[500]; for (int i = 0; i < a.length; i++) { seed = mix(seed); a[i] = (int) (seed >> 20); } sort(a, 0, a.length - 1);
        int bad = 0; for (int i = 1; i < a.length; i++) if (a[i - 1] > a[i]) bad++; System.out.println(bad + " " + a[0] + " " + a[499]);
        int[] b = a.clone(); System.arraycopy(b, 0, b, 3, 400); System.out.println(b[3] == a[0] && b[402] == a[399] && a[3] != b[3] ? "copied" : "wrong");
        StringBuilder sb = new StringBuilder("["); for (int i = 0; i < 5; i++) sb.append(i).append(',').append(table[i]).append(i % 2 == 0).append(' '); sb.append((String) null).append(3L);
        System.out.println(sb.toString() + sb.length() + "é😀x".substring(1, 3) + "abc".substring(1) + "abc".equals("ab".concat("c")) + "abc".equals(null) + "".isEmpty());
        double w = 0; for (int i = 0; i < 1000; i++) w += wave(i); System.out.println((long) (w * 1e6)); // C and Java round sines differently at the very end
        int[][] rows = new int[3][]; for (int i = 0; i < 3; i++) { rows[i] = new int[i + 1]; rows[i][i] = i * i; } rows[2][0] += 5; rows[2][0] <<= 2; long l = rows[2][0]++; counter += l; System.out.println(rows[2][0] + " " + rows[2][2] + " " + rows[2].length + " " + counter++ + " " + counter);
        long[] ls = { 1, 2, 3 }; ls[1] *= 7; ls[2] = ls[0]++ + ++ls[1]; System.out.println(ls[0] + " " + ls[1] + " " + ls[2] + " " + Math.min(-3L, 4L) + " " + Math.max(2.5, 1) + " " + Math.abs(-5) + " " + Math.floor(-1.5) + " " + Math.ceil(-1.5));
        outer: for (int i = 0; ; i++) for (int j = 0; j < i; j++) { if (i * j > 40) { System.out.println(i + "x" + j); break outer; } }
        String s1 = "same", s2 = "same"; System.out.println(s1 == s2 ? "one" : "two");
        System.out.println();
        System.out.println(outside(1));
    }
}
