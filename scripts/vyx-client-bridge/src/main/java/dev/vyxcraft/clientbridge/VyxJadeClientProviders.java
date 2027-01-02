package dev.vyxcraft.clientbridge;

import java.util.Locale;
import java.util.Map;
import net.minecraft.ChatFormatting;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.ResourceLocation;
import snownee.jade.api.EntityAccessor;
import snownee.jade.api.IEntityComponentProvider;
import snownee.jade.api.ITooltip;
import snownee.jade.api.config.IPluginConfig;
import snownee.jade.api.ui.BoxStyle;
import snownee.jade.api.ui.IElementHelper;
import snownee.jade.api.ui.ProgressStyle;

/**
 * Client-only Jade tooltip renderers for Vyx Boss/Ascendant info and Elemental Resonance marks.
 */
public final class VyxJadeClientProviders {
    private static final String[] TIER_NAMES = {
        "Frontier", "Frontier", "Skyfire", "Starlit", "Abyssal", "Cosmic", "Finale"
    };
    private static final int[] TIER_COLORS = {
        0xE0E1DD, 0xE0E1DD, 0x55FF55, 0x55FFFF, 0xC77DFF, 0xFFAA00, 0xFF55FF
    };

    private static final Map<String, Integer> SCHOOL_COLORS = Map.of(
        "fire", 0xFF6B35,
        "frost", 0x63D2FF,
        "lightning", 0xFFE066,
        "soul", 0x9B5DE5,
        "arcane", 0xC77DFF,
        "blood", 0xDC143C,
        "holy", 0xFFF3B0,
        "nature", 0x52B788,
        "tech", 0x00F5D4,
        "steel", 0xE0E1DD
    );

    private static final Map<String, String> SCHOOL_COMBOS = Map.of(
        "fire", "Frost / Nature / Tech / Arcane / Steel",
        "frost", "Fire / Lightning / Tech / Arcane / Steel",
        "lightning", "Frost / Tech / Arcane / Steel",
        "soul", "Holy / Blood / Tech / Arcane / Steel",
        "arcane", "Any Element (Overcharge)",
        "blood", "Soul / Tech / Arcane / Steel",
        "holy", "Soul / Tech / Arcane / Steel",
        "nature", "Fire / Tech / Arcane / Steel",
        "tech", "Any Element (Overload)",
        "steel", "Detonates Marks"
    );

    private VyxJadeClientProviders() {}

    public static final class BossProvider implements IEntityComponentProvider {
        public static final BossProvider INSTANCE = new BossProvider();
        public static final ResourceLocation UID = ResourceLocation.fromNamespaceAndPath("vyx", "boss_info");

        private BossProvider() {}

        @Override
        public ResourceLocation getUid() {
            return UID;
        }

        @Override
        public void appendTooltip(ITooltip tooltip, EntityAccessor accessor, IPluginConfig config) {
            CompoundTag data = accessor.getServerData();
            if (!data.contains("vyxBoss")) {
                return;
            }
            byte kind = data.getByte("vyxBoss");
            int tier = Math.max(1, Math.min(6, data.getByte("vyxTier")));
            int tierColor = TIER_COLORS[tier];

            MutableComponent header;
            if (kind == 3) {
                int phase = Math.max(1, data.getByte("vyxPhase"));
                int maxPhase = Math.max(1, data.getByte("vyxMaxPhase"));
                header = Component.translatable("jade.vyx.boss.ascendant", tier, phase, maxPhase);
            } else if (kind == 2) {
                header = Component.translatable("jade.vyx.boss.mini", tier);
            } else {
                header = Component.translatable("jade.vyx.boss.header", tier, TIER_NAMES[tier]);
            }
            tooltip.add(header.withStyle(style -> style.withColor(tierColor)));

            MutableComponent pills = null;
            int cap = data.getByte("vyxCap");
            if (cap > 0) {
                pills = appendPill(pills, Component.translatable("jade.vyx.boss.cap", cap).withStyle(ChatFormatting.GOLD));
            }
            int party = data.getShort("vyxParty");
            if (party > 100) {
                String multStr = String.format(Locale.ROOT, "%.2f", party / 100.0);
                pills = appendPill(pills, Component.translatable("jade.vyx.boss.party", multStr).withStyle(ChatFormatting.AQUA));
            } else if (accessor.showDetails() && !data.getBoolean("vyxPartyLock")) {
                pills = appendPill(pills, Component.translatable("jade.vyx.boss.solo").withStyle(ChatFormatting.GRAY));
            }
            if (data.getBoolean("vyxShield")) {
                pills = appendPill(pills, Component.translatable("jade.vyx.boss.shielded").withStyle(ChatFormatting.LIGHT_PURPLE));
            }
            if (pills != null) {
                tooltip.add(pills);
            }

            if (accessor.showDetails() && data.contains("vyxScaledHp")) {
                tooltip.add(
                    Component.translatable("jade.vyx.boss.scaled_hp", data.getInt("vyxScaledHp"))
                        .withStyle(ChatFormatting.DARK_GRAY)
                );
            }
        }

        private static MutableComponent appendPill(MutableComponent cur, MutableComponent next) {
            if (cur == null) {
                return next;
            }
            return cur.append(Component.literal(" · ").withStyle(ChatFormatting.DARK_GRAY)).append(next);
        }
    }

    public static final class ResonanceProvider implements IEntityComponentProvider {
        public static final ResonanceProvider INSTANCE = new ResonanceProvider();
        public static final ResourceLocation UID = ResourceLocation.fromNamespaceAndPath("vyx", "resonance");

        private ResonanceProvider() {}

        @Override
        public ResourceLocation getUid() {
            return UID;
        }

        @Override
        public void appendTooltip(ITooltip tooltip, EntityAccessor accessor, IPluginConfig config) {
            CompoundTag data = accessor.getServerData();
            if (data.contains("vyxResSchool")) {
                String school = data.getString("vyxResSchool");
                int ticks = Math.max(0, data.getShort("vyxResTicks"));
                int maxTicks = Math.max(1, data.getShort("vyxResMax"));
                if (ticks > 0 && !school.isEmpty()) {
                    float frac = Math.min(1.0f, ticks / (float) maxTicks);
                    int rgb = SCHOOL_COLORS.getOrDefault(school, 0xE0E1DD);
                    String pretty = Character.toUpperCase(school.charAt(0)) + school.substring(1);
                    String secStr = String.format(Locale.ROOT, "%.1f", ticks / 20.0);

                    IElementHelper helper = IElementHelper.get();
                    ProgressStyle style = helper.progressStyle()
                        .color(0xFF000000 | rgb, 0xFF000000 | darken(rgb))
                        .textColor(0xFFFFFFFF);
                    Component label = Component.translatable("jade.vyx.res.mark", pretty, secStr);
                    tooltip.add(helper.progress(frac, label, style, BoxStyle.getNestedBox(), true));

                    if (accessor.showDetails()) {
                        String combos = SCHOOL_COMBOS.get(school);
                        if (combos != null) {
                            tooltip.add(Component.translatable("jade.vyx.res.combo", combos).withStyle(ChatFormatting.GRAY));
                        }
                        int bonusPct = data.getShort("vyxResPct");
                        if (bonusPct > 0) {
                            tooltip.add(Component.translatable("jade.vyx.res.bonus", bonusPct).withStyle(ChatFormatting.LIGHT_PURPLE));
                        }
                    }
                }
            }

            if (data.contains("vyxShredTicks")) {
                int shredTicks = data.getShort("vyxShredTicks");
                if (shredTicks > 0) {
                    String amtStr = String.format(Locale.ROOT, "%.1f", data.getFloat("vyxShredAmt"));
                    String secStr = String.format(Locale.ROOT, "%.1f", shredTicks / 20.0);
                    tooltip.add(Component.translatable("jade.vyx.res.shred", amtStr, secStr).withStyle(ChatFormatting.AQUA));
                }
            }

            if (accessor.showDetails() && data.contains("vyxResCd")) {
                int cd = data.getShort("vyxResCd");
                if (cd > 0) {
                    String cdStr = String.format(Locale.ROOT, "%.1f", cd / 20.0);
                    tooltip.add(Component.translatable("jade.vyx.res.cd", cdStr).withStyle(ChatFormatting.GRAY));
                }
            }
        }

        private static int darken(int rgb) {
            int r = ((rgb >> 16) & 0xFF) * 2 / 3;
            int g = ((rgb >> 8) & 0xFF) * 2 / 3;
            int b = (rgb & 0xFF) * 2 / 3;
            return (r << 16) | (g << 8) | b;
        }
    }
}
