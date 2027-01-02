package dev.vyxcraft.clientbridge;

import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.network.PacketDistributor;

/**
 * Server-side entry point called from KubeJS (vyx_waypoint_sync.js) to push
 * vyx:atmosphere_state payloads safely to real players.
 */
public final class VyxAtmosphereBridge {
    private VyxAtmosphereBridge() {}

    public static void sendToPlayer(
        ServerPlayer player,
        String surgeId,
        boolean active,
        int tintRgb,
        float fogDensity,
        float bloodMoon
    ) {
        if (player == null || player instanceof FakePlayer || player.connection == null) {
            return;
        }
        String safeId = surgeId == null ? "" : surgeId;
        float safeDensity = Math.max(0.0f, Math.min(1.0f, fogDensity));
        float safeBlood = Math.max(0.0f, Math.min(1.0f, bloodMoon));
        PacketDistributor.sendToPlayer(
            player,
            new VyxAtmospherePayload(safeId, active, tintRgb & 0xFFFFFF, safeDensity, safeBlood)
        );
    }

    public static void clearForPlayer(ServerPlayer player) {
        sendToPlayer(player, "", false, 0xFFFFFF, 0.0f, 0.0f);
    }
}
