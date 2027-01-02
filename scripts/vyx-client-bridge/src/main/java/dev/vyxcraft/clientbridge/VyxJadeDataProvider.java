package dev.vyxcraft.clientbridge;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import snownee.jade.api.EntityAccessor;
import snownee.jade.api.IServerDataProvider;

/**
 * O(1) server-side Jade telemetry provider. Reads mirrored Vyx persistentData keys directly
 * without touching KubeJS runtime globals; zero bytes sent for ordinary passive/hostile mobs.
 */
public final class VyxJadeDataProvider implements IServerDataProvider<EntityAccessor> {
    public static final VyxJadeDataProvider INSTANCE = new VyxJadeDataProvider();
    public static final ResourceLocation UID = ResourceLocation.fromNamespaceAndPath("vyx", "entity_data");

    private VyxJadeDataProvider() {}

    @Override
    public ResourceLocation getUid() {
        return UID;
    }

    @Override
    public void appendServerData(CompoundTag data, EntityAccessor accessor) {
        Entity entity = accessor.getEntity();
        if (entity == null || entity instanceof Player) {
            return;
        }
        CompoundTag pd = entity.getPersistentData();
        if (pd.isEmpty()) {
            return;
        }

        boolean isAsc = pd.getBoolean("vyx_ascendant");
        boolean isBoss = pd.getBoolean("vyx_boss_v2");
        if (isAsc || isBoss) {
            byte kind = isAsc ? (byte) 3 : (pd.getBoolean("vyx_mini") ? (byte) 2 : (byte) 1);
            data.putByte("vyxBoss", kind);
            int tier = pd.contains("vyx_tier") ? pd.getInt("vyx_tier") : (isAsc ? 3 : 1);
            data.putByte("vyxTier", (byte) Math.max(1, Math.min(6, tier)));

            float cap = pd.getFloat("vyx_hit_cap");
            if (cap > 0.001f) {
                data.putByte("vyxCap", (byte) Math.round(cap * 100.0f));
            }

            double partyMult = isAsc ? pd.getDouble("vyx_asc_party") : pd.getDouble("vyx_party_mult");
            if (partyMult >= 1.0) {
                data.putShort("vyxParty", (short) Math.round(partyMult * 100.0));
            }
            data.putBoolean("vyxPartyLock", isAsc || pd.getBoolean("vyx_party_locked"));

            double scaledHp = pd.getDouble("vyx_scaled_hp");
            if (scaledHp > 0.5) {
                data.putInt("vyxScaledHp", (int) Math.round(scaledHp));
            }

            if (isAsc) {
                int phase = Math.max(1, (int) Math.round(pd.getDouble("vyx_bar_phase")));
                int maxPhase = pd.contains("vyx_asc_max_phase") ? Math.max(1, pd.getInt("vyx_asc_max_phase")) : 3;
                data.putByte("vyxPhase", (byte) phase);
                data.putByte("vyxMaxPhase", (byte) maxPhase);
                if (pd.getBoolean("vyx_asc_shielded")) {
                    data.putBoolean("vyxShield", true);
                }
            }
        }

        MinecraftServer server = entity.getServer();
        if (server == null) {
            return;
        }
        int nowTick = server.getTickCount();

        if (pd.contains("vyx_res_exp")) {
            int rem = pd.getInt("vyx_res_exp") - nowTick;
            // Clock-reset guard: reject stale persisted expiry ticks after a server restart.
            if (rem > 0 && rem <= 160) {
                String school = pd.getString("vyx_res_school");
                if (!school.isEmpty()) {
                    data.putString("vyxResSchool", school);
                    data.putShort("vyxResTicks", (short) rem);
                    data.putShort("vyxResMax", (short) 120);
                    int bonusPct = pd.getInt("vyx_res_pct");
                    if (bonusPct > 0) {
                        data.putShort("vyxResPct", (short) bonusPct);
                    }
                }
            }
        }

        if (pd.contains("vyx_res_cd")) {
            int cdRem = pd.getInt("vyx_res_cd") - nowTick;
            if (cdRem > 0 && cdRem <= 120) {
                data.putShort("vyxResCd", (short) cdRem);
            }
        }

        if (pd.contains("vyx_res_shred_exp")) {
            int shredRem = pd.getInt("vyx_res_shred_exp") - nowTick;
            if (shredRem > 0 && shredRem <= 240) {
                data.putShort("vyxShredTicks", (short) shredRem);
                data.putFloat("vyxShredAmt", pd.getFloat("vyx_res_shred_amt"));
            }
        }
    }
}
