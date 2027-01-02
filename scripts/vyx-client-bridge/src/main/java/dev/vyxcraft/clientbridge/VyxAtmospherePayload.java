package dev.vyxcraft.clientbridge;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;

public record VyxAtmospherePayload(
    String surgeId,
    boolean active,
    int tintRgb,
    float fogDensity,
    float bloodMoon
) implements CustomPacketPayload {

    public static final CustomPacketPayload.Type<VyxAtmospherePayload> TYPE =
        new CustomPacketPayload.Type<>(ResourceLocation.fromNamespaceAndPath("vyx", "atmosphere_state"));

    public static final StreamCodec<ByteBuf, VyxAtmospherePayload> STREAM_CODEC = StreamCodec.composite(
        ByteBufCodecs.STRING_UTF8, VyxAtmospherePayload::surgeId,
        ByteBufCodecs.BOOL, VyxAtmospherePayload::active,
        ByteBufCodecs.VAR_INT, VyxAtmospherePayload::tintRgb,
        ByteBufCodecs.FLOAT, VyxAtmospherePayload::fogDensity,
        ByteBufCodecs.FLOAT, VyxAtmospherePayload::bloodMoon,
        VyxAtmospherePayload::new
    );

    @Override
    public Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }
}
