// Run: <java17> -cp nashorn-core-15.4;asm;asm-tree;asm-commons;asm-util;asm-analysis;coremods-5.2.4 (all in ModrinthApp/meta/libraries) org.openjdk.nashorn.tools.Shell tanystropheus_serverfix_test.js -- <profile> <ModrinthApp/meta> <temp dir>
// Nashorn test: run the coremod on TanystropheusMod, then load + verify the class with every @OnlyIn(CLIENT) class refused,
// the way Forge's RuntimeDistCleaner does on a dedicated server. Args: <profile> <meta> <scratch>
var prof = arguments[0], meta = arguments[1], scratch = arguments[2];
var File = java.io.File, ZipFile = java.util.zip.ZipFile, Files = java.nio.file.Files;
var ClassReader = Java.type('org.objectweb.asm.ClassReader'), ClassNode = Java.type('org.objectweb.asm.tree.ClassNode');
var ClassWriter = Java.type('org.objectweb.asm.ClassWriter');
var CLS = 'com/tanystropheus/TanystropheusMod';

load(prof + '/pack_tools/tanystropheus_serverfix/tanystropheus_serverfix.js');
var logs = [];
ASMAPI = { log: function (l, m) { logs.push(l + ' ' + m); print('  coremod log: ' + l + ' ' + m); } };

// 1. transform with the real coremod
var tz = new ZipFile(prof + '/mods/tanystropheus.jar');
var orig = tz.getInputStream(tz.getEntry(CLS + '.class')).readAllBytes();
var cn = new ClassNode(); new ClassReader(orig).accept(cn, 0);
var cm = initializeCoreMod()['tanystropheus_config_screen'];
if (cm.target.name != CLS.replace(/\//g, '.')) throw 'wrong target ' + cm.target.name;
cn = cm.transformer(cn);
var cw = new ClassWriter(ClassWriter.COMPUTE_MAXS); cn.accept(cw);
var outDir = new File(scratch, 'patched_classes');
var outFile = new File(outDir, CLS + '.class'); outFile.getParentFile().mkdirs();
Files.write(outFile.toPath(), cw.toByteArray());
if (logs.length != 1 || logs[0].indexOf('INFO') != 0) throw 'coremod did not patch: ' + logs;

// 2. client-only classes, as marked for Forge's dist cleaner
var blocked = new java.util.HashSet();
function isClient(list) {
    if (list == null) return false;
    for (var i = 0; i < list.size(); i++) {
        var a = list.get(i); if (a.desc != 'Lnet/minecraftforge/api/distmarker/OnlyIn;' || a.values == null) continue;
        for (var k = 1; k < a.values.size(); k += 2) { var v = a.values.get(k); if (v.length == 2 && v[1] == 'CLIENT') return true; }
    }
    return false;
}
var mcJars = [meta + '/libraries/net/minecraftforge/forge/1.20.1-47.4.29/forge-1.20.1-47.4.29-client.jar',
              meta + '/libraries/net/minecraft/client/1.20.1-20230612.114412/client-1.20.1-20230612.114412-srg.jar',
              meta + '/libraries/net/minecraftforge/forge/1.20.1-47.4.29/forge-1.20.1-47.4.29-universal.jar'];
mcJars.forEach(function (j) {
    var z = new ZipFile(j), e = z.entries();
    while (e.hasMoreElements()) {
        var en = e.nextElement(), n = en.getName(); if (!n.endsWith('.class')) continue;
        var c = new ClassNode(); new ClassReader(z.getInputStream(en).readAllBytes()).accept(c, ClassReader.SKIP_CODE | ClassReader.SKIP_DEBUG | ClassReader.SKIP_FRAMES);
        if (isClient(c.visibleAnnotations) || isClient(c.invisibleAnnotations)) blocked.add(n.slice(0, -6).replace(/\//g, '.'));
    }
});
print('client-only classes: ' + blocked.size() + ', Screen blocked: ' + blocked.contains('net.minecraft.client.gui.screens.Screen'));
if (!blocked.contains('net.minecraft.client.gui.screens.Screen')) throw 'dist markers not found, test would prove nothing';

// 3. classpath: mods, patched Minecraft, Forge, libraries
var base = [];
Java.from(new File(prof, 'mods').listFiles()).forEach(function (f) { if (f.getName().endsWith('.jar')) base.push(f); });
mcJars.forEach(function (j) { base.push(new File(j)); });
var v = JSON.parse(new java.lang.String(Files.readAllBytes(new File(meta + '/versions/1.20.1-47.4.29/1.20.1-47.4.29.json').toPath())));
v.libraries.forEach(function (l) {
    var p = l.name.split(':'), path = p[0].replace(/\./g, '/') + '/' + p[1] + '/' + p[2] + '/' + p[1] + '-' + p[2] + (p[3] ? '-' + p[3] : '') + '.jar';
    var f = new File(meta + '/libraries/' + path); if (f.exists()) base.push(f);
});

function attempt(label, first) {
    var files = (first ? [first] : []).concat(base);
    var urls = Java.to(files.map(function (f) { return f.toURI().toURL(); }), 'java.net.URL[]');
    var L = Java.extend(java.net.URLClassLoader, {
        findClass: function (name) {
            if (blocked.contains(name) || name.startsWith('net.minecraft.client.') || name.startsWith('com.mojang.blaze3d.')) throw new java.lang.RuntimeException('Attempted to load class ' + name + ' for invalid dist DEDICATED_SERVER');
            return Java.super(ldr).findClass(name);
        }
    });
    var ldr = new L(urls, java.lang.ClassLoader.getPlatformClassLoader());
    try {
        java.lang.Class.forName(CLS.replace(/\//g, '.'), false, ldr).getDeclaredConstructors();  // what FML does
        print(label + ': LOADS'); return true;
    } catch (e) {
        var t = e, msg = '';
        while (t != null) { msg += '\n    ' + t; t = t.getCause ? t.getCause() : null; }
        print(label + ': FAILS' + msg); return false;
    }
}
var control = attempt('original class (control)', null);
var fixed = attempt('with coremod', outDir);
if (control || !fixed) { print('TEST FAILED'); exit(1); }
print('TEST PASSED');
