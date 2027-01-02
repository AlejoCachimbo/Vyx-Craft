package dev.vyxcraft.clientbridge;

import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;
import net.neoforged.neoforge.network.registration.PayloadRegistrar;

@Mod("vyx_client_bridge")
public final class VyxClientBridgeMod {
    public static final String MOD_ID = "vyx_client_bridge";

    public VyxClientBridgeMod(IEventBus modBus, Dist dist) {
        modBus.addListener(this::onRegisterPayloads);
        if (dist == Dist.CLIENT) {
            VyxAtmosphereClient.register();
        }
    }

    private void onRegisterPayloads(RegisterPayloadHandlersEvent event) {
        PayloadRegistrar registrar = event.registrar("1").optional();
        registrar.playToClient(
            VyxAtmospherePayload.TYPE,
            VyxAtmospherePayload.STREAM_CODEC,
            (payload, context) -> {
                if (FMLEnvironment.dist == Dist.CLIENT) {
                    VyxAtmosphereClient.handlePayload(payload, context);
                }
            }
        );
    }
}
