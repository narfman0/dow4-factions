// Reads Space Marine 2 clips (.sani, with the .sani_data file beside it when the clip is streamed) with the reader
// from Saber's Mod Tools and writes them as plain arrays for sm2.py.
//   sm2anim read <out folder> <clip.sani>...
//   sm2anim write <in.anim> <out.sani> [stream]     (self test only: makes a clip from arrays)
// .anim, little endian: "SANM" i32 frames, i32 bones, f32 fps, i32 hasRoot; bones x (i32 length, utf8);
//   frames x bones x (f32 pos[3], f32 quat xyzw); when hasRoot: frames x (f32 pos[3], f32 quat xyzw)
//   i32 events x (i32 length, utf8 track; f32 start, f32 duration as shares of the clip; u32 id)
using System.Text;
using Saber.Common.Math;
using Saber.Format.FioSaveLoad;
using Saber.Format.FioSaveLoad.Compression;

static class Program
{
    static void Str(BinaryWriter w, string s) { var b = Encoding.UTF8.GetBytes(s); w.Write(b.Length); w.Write(b); }
    static void Trs(BinaryWriter w, Vector3 p, Quaternion q)
    { w.Write(p.X); w.Write(p.Y); w.Write(p.Z); w.Write(q.X); w.Write(q.Y); w.Write(q.Z); w.Write(q.W); }

    static T[][] Unpack<T>(T[] rest, T[][] frames, ushort[] moving)
    {
        var all = rest.Select(r => Enumerable.Repeat(r, frames.Length).ToArray()).ToArray();
        for (int m = 0; m < moving.Length; m++)
            for (int f = 0; f < frames.Length; f++) all[moving[m]][f] = frames[f][m];
        return all;
    }

    static void Read(string path, string outDir)
    {
        var a = new SaberAnimation();
        using (var r = new BinaryReader(File.OpenRead(path))) a.Load(r);
        if (a.LoadOnDemand)
        {
            var side = path + "_data";
            if (!File.Exists(side)) throw new Exception("streamed clip without " + Path.GetFileName(side));
            using var r = new BinaryReader(File.OpenRead(side));
            a.LoadData(r);
        }
        if (a.RegularAnimation == null) throw new Exception("no regular layer (additive only)");
        // clips stored without quantisation: Saber's own unpacking has a loop that never runs, so it is done here
        var d = a.RegularAnimation is SaberAnimation.AnimationOptimized o
            ? new AnimationData(o.PositionFrames.Length, Unpack(o.FixedPositions, o.PositionFrames, o.AnimatedPositionsToRigMap),
                                Unpack(o.FixedRotations, o.RotationFrames, o.AnimatedRotationsToRigMap), Array.Empty<float[]>())
            : a.RegularAnimation.GetAnimationData();
        int n = a.TransformChannels.Length;
        var dst = Path.Combine(outDir, Path.GetFileNameWithoutExtension(path) + ".anim");
        using var w = new BinaryWriter(File.Create(dst));
        w.Write(Encoding.ASCII.GetBytes("SANM"));
        w.Write(d.FramesCount); w.Write(n); w.Write(a.SampleFrequency); w.Write(a.Trajectory != null ? 1 : 0);
        foreach (var c in a.TransformChannels) Str(w, c.TrimEnd('\0'));
        for (int f = 0; f < d.FramesCount; f++)
            for (int b = 0; b < n; b++) Trs(w, d.Positions[b][f], d.Rotations[b][f]);
        if (a.Trajectory != null)
        {
            var t = a.Trajectory.GetTrajectoryData();
            for (int f = 0; f < d.FramesCount; f++) Trs(w, t.DeltaPositions[f], t.DeltaRotations[f]);
        }
        var ev = (a.EventTracks ?? new()).SelectMany(k => k.Value.Events.Select(e => (k.Key, e))).ToList();
        w.Write(ev.Count);
        foreach (var (k, e) in ev) { Str(w, k); w.Write(e.StartTime); w.Write(e.Duration); w.Write(e.UserData); }
        Console.WriteLine($"ok {Path.GetFileNameWithoutExtension(path)} frames={d.FramesCount} bones={n} fps={a.SampleFrequency} " +
            $"{a.RegularAnimation.Compression}{(a.LoadOnDemand ? " streamed" : "")}{(a.Trajectory != null ? " root" : "")} events={ev.Count}");
    }

    static void Write(string src, string dst, bool stream)
    {
        using var r = new BinaryReader(File.OpenRead(src));
        r.ReadBytes(4);
        int frames = r.ReadInt32(), n = r.ReadInt32(); float fps = r.ReadSingle(); r.ReadInt32();
        var names = Enumerable.Range(0, n).Select(_ => Encoding.UTF8.GetString(r.ReadBytes(r.ReadInt32()))).ToArray();
        var p = Enumerable.Range(0, n).Select(_ => new Vector3[frames]).ToArray();
        var q = Enumerable.Range(0, n).Select(_ => new Quaternion[frames]).ToArray();
        for (int f = 0; f < frames; f++)
            for (int b = 0; b < n; b++)
            {
                p[b][f] = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle());
                q[b][f] = new Quaternion(r.ReadSingle(), r.ReadSingle(), r.ReadSingle(), r.ReadSingle());
            }
        var a = new SaberAnimation
        {
            Duration = (frames - 1) / fps, SampleFrequency = fps, KeyFramesCount = frames, TransformChannels = names,
            FloatChannels = Array.Empty<string>(), LoadOnDemand = stream, PreloadedSegmentDuration = 0.1f, EventTracks = new(),
        };
        a.RegularAnimation = AnimationQuantization.Optimize(new AnimationData(frames, p, q, Array.Empty<float[]>()),
            new CompressionOptions { FixedValueTolerance = 1e-9f });
        using (var w = new BinaryWriter(File.Create(dst))) a.Save(w);
        if (stream) using (var w = new BinaryWriter(File.Create(dst + "_data"))) a.SaveData(w);
    }

    static int Main(string[] v)
    {
        if (v.Length >= 3 && v[0] == "write") { Write(v[1], v[2], v.Length > 3); return 0; }
        if (v.Length < 3 || v[0] != "read") { Console.Error.WriteLine("sm2anim read <out folder> <clip.sani>..."); return 2; }
        int bad = 0;
        Directory.CreateDirectory(v[1]);
        foreach (var f in v.Skip(2))
            try { Read(f, v[1]); }
            catch (Exception e) { bad++; Console.WriteLine($"FAIL {Path.GetFileName(f)}: {e.Message}"); }
        return bad > 0 ? 1 : 0;
    }
}
