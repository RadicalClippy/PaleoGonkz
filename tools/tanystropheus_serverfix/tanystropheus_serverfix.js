// TanystropheusMod's config-screen lambda returns AddonConfigScreen as Screen. To check that, the JVM verifier loads
// the client-only Screen class, which a dedicated server refuses. A `checkcast Screen` before the return makes the types
// match by name, so the verifier never loads Screen. Client behaviour is unchanged.
var ASMAPI = Java.type('net.minecraftforge.coremod.api.ASMAPI');
var Opcodes = Java.type('org.objectweb.asm.Opcodes');
var TypeInsnNode = Java.type('org.objectweb.asm.tree.TypeInsnNode');
var SCREEN = 'net/minecraft/client/gui/screens/Screen';
var DESC = '(Lnet/minecraft/client/Minecraft;L' + SCREEN + ';)L' + SCREEN + ';';

function initializeCoreMod() {
    return {
        'tanystropheus_config_screen': {
            'target': { 'type': 'CLASS', 'name': 'com.tanystropheus.TanystropheusMod' },
            'transformer': function (cls) {
                var patched = 0;
                for (var i = 0; i < cls.methods.size(); i++) {
                    var m = cls.methods.get(i);
                    if (m.desc != DESC) continue;
                    var insns = m.instructions.toArray();
                    for (var j = 0; j < insns.length; j++) {
                        if (insns[j].getOpcode() == Opcodes.ARETURN) {
                            m.instructions.insertBefore(insns[j], new TypeInsnNode(Opcodes.CHECKCAST, SCREEN));
                            patched++;
                        }
                    }
                }
                if (patched == 0) ASMAPI.log('WARN', 'tanystropheus_serverfix: config screen lambda not found, nothing patched');
                else ASMAPI.log('INFO', 'tanystropheus_serverfix: added checkcast before ' + patched + ' return(s)');
                return cls;
            }
        }
    };
}
