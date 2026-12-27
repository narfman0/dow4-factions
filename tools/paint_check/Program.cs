using System;
using System.Diagnostics;
using System.IO;

// paint_check <picture.dds> <shares.dds> <out.dds> <nine colour differences>: the plugin's recolouring without the game
var d = new float[9];
for (int i = 0; i < 9; i++) d[i] = float.Parse(args[3 + i], System.Globalization.CultureInfo.InvariantCulture);
byte[] pic = File.ReadAllBytes(args[0]), share = File.ReadAllBytes(args[1]);
var t = Stopwatch.StartNew();
var o = DoW4Factions.Recolour.Mix(pic, share, d);
var first = t.ElapsedMilliseconds;
t.Restart();
o = DoW4Factions.Recolour.Mix(pic, share, d);
Console.WriteLine($"{first} ms, again {t.ElapsedMilliseconds} ms");
File.WriteAllBytes(args[2], o);
