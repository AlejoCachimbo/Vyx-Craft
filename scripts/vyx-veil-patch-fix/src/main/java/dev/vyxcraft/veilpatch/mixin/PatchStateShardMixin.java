package dev.vyxcraft.veilpatch.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;

@Mixin(targets = "foundry.veil.impl.client.render.pipeline.PatchStateShard", remap = false)
abstract class PatchStateShardMixin {
    // Veil 4.6.0's cleanup lambda resets GL_PATCH_VERTICES after drawing.
    @ModifyConstant(method = "lambda$new$1()V", constant = @Constant(intValue = 1), require = 1, allow = 1)
    private static int vyxRestoreDefaultPatchSize(int original) {
        return 3;
    }
}
