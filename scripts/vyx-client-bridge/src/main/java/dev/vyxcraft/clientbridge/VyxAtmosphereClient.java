package dev.vyxcraft.clientbridge;

import java.lang.reflect.Method;
import net.minecraft.world.level.material.FogType;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.network.handling.IPayloadContext;

/**
 * Client-only atmosphere state receiver & smoothly lerped fog/sky horizon tint renderer.
 * Loaded ONLY on Dist.CLIENT. Respects Iris shaders when active.
 */
public final class VyxAtmosphereClient {
    private static final float LERP_RATE = 0.02f; // ~5s smooth transition

    private static String targetSurgeId = "";
    private static boolean targetActive = false;
    private static float targetR = 1.0f;
    private static float targetG = 1.0f;
    private static float targetB = 1.0f;
    private static float targetFogDensity = 0.0f;
    private static float targetBloodMoon = 0.0f;

    private static float curIntensity = 0.0f;
    private static float curR = 1.0f;
    private static float curG = 1.0f;
    private static float curB = 1.0f;
    private static float curFogDensity = 0.0f;
    private static float curBloodMoon = 0.0f;

    private static boolean irisChecked = false;
    private static Object irisApiInstance = null;
    private static Method irisShaderInUseMethod = null;

    private VyxAtmosphereClient() {}

    static void register() {
        NeoForge.EVENT_BUS.addListener(VyxAtmosphereClient::onClientTick);
        NeoForge.EVENT_BUS.addListener(VyxAtmosphereClient::onLoggingOut);
        NeoForge.EVENT_BUS.addListener(VyxAtmosphereClient::onComputeFogColor);
        NeoForge.EVENT_BUS.addListener(VyxAtmosphereClient::onRenderFog);
    }

    static void handlePayload(VyxAtmospherePayload payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            targetSurgeId = payload.surgeId();
            targetActive = payload.active();
            if (targetActive) {
                int rgb = payload.tintRgb();
                targetR = ((rgb >> 16) & 0xFF) / 255.0f;
                targetG = ((rgb >> 8) & 0xFF) / 255.0f;
                targetB = (rgb & 0xFF) / 255.0f;
                targetFogDensity = Math.max(0.0f, Math.min(1.0f, payload.fogDensity()));
                targetBloodMoon = Math.max(0.0f, Math.min(1.0f, payload.bloodMoon()));
            } else {
                targetFogDensity = 0.0f;
                targetBloodMoon = 0.0f;
            }
        });
    }

    private static void onClientTick(ClientTickEvent.Post event) {
        float goal = targetActive ? 1.0f : 0.0f;
        curIntensity = moveToward(curIntensity, goal, LERP_RATE);
        curFogDensity = moveToward(curFogDensity, targetFogDensity, LERP_RATE);
        curBloodMoon = moveToward(curBloodMoon, targetBloodMoon, LERP_RATE);
        if (targetActive) {
            curR = lerp(curR, targetR, 0.08f);
            curG = lerp(curG, targetG, 0.08f);
            curB = lerp(curB, targetB, 0.08f);
        }
    }

    private static void onLoggingOut(ClientPlayerNetworkEvent.LoggingOut event) {
        targetSurgeId = "";
        targetActive = false;
        targetFogDensity = 0.0f;
        targetBloodMoon = 0.0f;
        curIntensity = 0.0f;
        curFogDensity = 0.0f;
        curBloodMoon = 0.0f;
    }

    private static void onComputeFogColor(ViewportEvent.ComputeFogColor event) {
        if (curIntensity <= 0.005f) {
            return;
        }
        // Keep tint gentler when an Iris shaderpack is active so we complement rather than fight shaders.
        float shaderScale = isIrisShaderInUse() ? 0.28f : 0.55f;
        float blend = Math.max(0.0f, Math.min(0.75f, curIntensity * (0.35f + curFogDensity * 0.65f) * shaderScale));
        if (blend <= 0.001f) {
            return;
        }
        event.setRed(lerp(event.getRed(), curR, blend));
        event.setGreen(lerp(event.getGreen(), curG, blend));
        event.setBlue(lerp(event.getBlue(), curB, blend));
    }

    private static void onRenderFog(ViewportEvent.RenderFog event) {
        if (curIntensity <= 0.01f || curFogDensity <= 0.01f) {
            return;
        }
        // Never override underwater, lava, powdered snow, or darkness/blindness fog.
        if (event.getType() != FogType.NONE) {
            return;
        }
        float shaderScale = isIrisShaderInUse() ? 0.20f : 0.40f;
        float factor = Math.max(0.45f, 1.0f - (curIntensity * curFogDensity * shaderScale));
        if (factor >= 0.995f) {
            return;
        }
        event.scaleNearPlaneDistance(Math.max(0.65f, factor));
        event.scaleFarPlaneDistance(factor);
        event.setCanceled(true);
    }

    private static boolean isIrisShaderInUse() {
        if (!irisChecked) {
            irisChecked = true;
            try {
                Class<?> apiClass = Class.forName("net.irisshaders.iris.api.v0.IrisApi");
                Method getInst = apiClass.getMethod("getInstance");
                irisApiInstance = getInst.invoke(null);
                irisShaderInUseMethod = apiClass.getMethod("isShaderPackInUse");
            } catch (Throwable ignored) {
                irisApiInstance = null;
                irisShaderInUseMethod = null;
            }
        }
        if (irisApiInstance != null && irisShaderInUseMethod != null) {
            try {
                return Boolean.TRUE.equals(irisShaderInUseMethod.invoke(irisApiInstance));
            } catch (Throwable ignored) {
                return false;
            }
        }
        return false;
    }

    private static float lerp(float a, float b, float t) {
        return a + (b - a) * t;
    }

    private static float moveToward(float cur, float target, float step) {
        if (cur < target) {
            return Math.min(target, cur + step);
        }
        return Math.max(target, cur - step);
    }

    public static String getSurgeId() { return targetSurgeId; }
    public static float getIntensity() { return curIntensity; }
    public static float getBloodMoon() { return curBloodMoon; }
    public static float getTintR() { return curR; }
    public static float getTintG() { return curG; }
    public static float getTintB() { return curB; }
}
