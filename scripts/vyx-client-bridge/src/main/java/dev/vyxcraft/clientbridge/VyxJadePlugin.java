package dev.vyxcraft.clientbridge;

import net.minecraft.world.entity.LivingEntity;
import snownee.jade.api.IWailaClientRegistration;
import snownee.jade.api.IWailaCommonRegistration;
import snownee.jade.api.IWailaPlugin;
import snownee.jade.api.WailaPlugin;

@WailaPlugin("vyx")
public final class VyxJadePlugin implements IWailaPlugin {
    @Override
    public void register(IWailaCommonRegistration registration) {
        registration.registerEntityDataProvider(VyxJadeDataProvider.INSTANCE, LivingEntity.class);
    }

    @Override
    public void registerClient(IWailaClientRegistration registration) {
        registration.registerEntityComponent(VyxJadeClientProviders.BossProvider.INSTANCE, LivingEntity.class);
        registration.registerEntityComponent(VyxJadeClientProviders.ResonanceProvider.INSTANCE, LivingEntity.class);
    }
}
