package com.transformersmod.entity;

import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import org.jetbrains.annotations.Nullable;
import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.animation.*;
import software.bernie.geckolib.animatable.instance.SingletonAnimatableInstanceCache;

/**
 * Nave espacial (A Arca / Nemesis) — modelos Blockbench em modelos-blockbench/.
 * Voa sem gravidade; monte com botão direito e olhe para onde quer ir.
 */
public abstract class SpaceshipEntity extends PathfinderMob implements GeoEntity {
    private final AnimatableInstanceCache cache = new SingletonAnimatableInstanceCache(this);

    protected SpaceshipEntity(EntityType<? extends PathfinderMob> type, Level level) {
        super(type, level);
        this.setNoGravity(true);
    }

    @Override protected void registerGoals() { /* nave não anda com IA de solo */ }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<>(this, "ship", 10, state ->
                state.setAnimation(RawAnimation.begin().thenLoop("01_Cruzeiro"))));
    }

    @Override public AnimatableInstanceCache getAnimatableInstanceCache() { return this.cache; }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide()) return;
        LivingEntity rider = getControllingPassenger();
        if (rider instanceof Player player) {
            this.yRot = player.getYRot();
            this.setYHeadRot(player.getYRot());
            this.setXRot(player.getXRot() * 0.7f);
            var look = player.getLookAngle();
            var motion = new net.minecraft.world.phys.Vec3(look.x * 0.85, look.y * 0.6, look.z * 0.85);
            this.setDeltaMovement(motion);
            this.move(MoverType.SELF, motion);
        } else {
            this.setDeltaMovement(0, 0, 0);
        }
    }

    @Override
    public InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (level().isClientSide()) return InteractionResult.SUCCESS;
        if (this.getFirstPassenger() == null) {
            player.startRiding(this);
            return InteractionResult.CONSUME;
        }
        return super.mobInteract(player, hand);
    }

    @Nullable
    @Override
    public LivingEntity getControllingPassenger() {
        var p = this.getFirstPassenger();
        return p instanceof LivingEntity living ? living : null;
    }

    @Override public boolean causeFallDamage(float fallDistance, float multiplier,
                                             net.minecraft.world.damagesource.DamageSource source) {
        return false;
    }
}
