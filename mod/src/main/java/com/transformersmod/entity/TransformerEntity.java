package com.transformersmod.entity;

import com.transformersmod.item.ModItems;
import net.minecraft.ChatFormatting;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.WanderGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import org.jetbrains.annotations.Nullable;
import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.animation.*;
import software.bernie.geckolib.animatable.instance.SingletonAnimatableInstanceCache;

/**
 * Base de todos os Transformers jogáveis do mod.
 *
 * <p>Transformação animada (igual aos filmes do Michael Bay): segure Shift
 * e clique com o botão direito para alternar robô &harr; veículo. O
 * AllSpark no inventário elimina o tempo de recarga. Sem Shift, o clique
 * monta no Transformer em modo veículo (dirija olhando para onde quer ir).</p>
 */
public abstract class TransformerEntity extends PathfinderMob implements GeoEntity {
    protected static final EntityDataAccessor<Boolean> CAR_MODE =
            SynchedEntityData.defineId(TransformerEntity.class, EntityDataSerializers.BOOLEAN);
    protected static final EntityDataAccessor<Boolean> TRANSFORMING =
            SynchedEntityData.defineId(TransformerEntity.class, EntityDataSerializers.BOOLEAN);

    private final AnimatableInstanceCache cache = new SingletonAnimatableInstanceCache(this);
    protected int transformStage = 0;      // 0 = nenhuma, 1 = animação principal, 2 = pose final do veículo
    protected int transformTimer = 0;
    protected int transformCooldown = 0;

    protected TransformerEntity(EntityType<? extends PathfinderMob> type, Level level) {
        super(type, level);
    }

    // ---- ganchos das subclasses (nomes vêm das animações do .bbmodel) ----
    protected abstract String robotIdleAnim();
    protected abstract String robotWalkAnim();
    protected abstract String robotAttackAnim();
    protected abstract String carDriveAnim();
    /** Animação robô->veículo. {@code null} = este modelo ainda não tem modo veículo no Blockbench. */
    @Nullable protected abstract String transformToCarAnim();
    protected abstract String transformToRobotAnim();
    protected abstract String carPoseAnim();
    protected abstract int transformToCarTicks();
    protected abstract int transformToRobotTicks();
    protected abstract double carSpeedBonus();
    protected abstract String modelName();

    public boolean isCarMode() { return entityData.get(CAR_MODE); }
    public boolean isTransforming() { return entityData.get(TRANSFORMING); }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(CAR_MODE, false);
        builder.define(TRANSFORMING, false);
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(1, new MeleeAttackGoal(this, 1.0, true) {
            @Override protected boolean canPerformAttack(LivingEntity entity) {
                return !isCarMode() && !isTransforming() && super.canPerformAttack(entity);
            }
        });
        this.goalSelector.addGoal(4, new WanderGoal(this, isCarMode() ? 1.6 : 0.7));
        this.goalSelector.addGoal(5, new LookAtPlayerGoal(this, Player.class, 12.0f));
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<>(this, "main", 5, this::predicate));
    }

    private PlayState predicate(AnimationState<TransformerEntity> state) {
        String anim;
        boolean loop;
        if (isTransforming()) {
            if (transformStage == 2) { anim = carPoseAnim(); loop = false; }
            else { anim = isCarMode() ? transformToRobotAnim() : transformToCarAnim(); loop = false; }
            if (anim == null) anim = robotIdleAnim();
        } else if (isCarMode()) {
            anim = getDeltaMovement().horizontalLength() > 0.05 ? carDriveAnim() : carPoseAnim();
            loop = true;
        } else if (this.swinging) {
            anim = robotAttackAnim(); loop = false;
        } else if (state.isMoving() || getDeltaMovement().horizontalLength() > 0.05) {
            anim = robotWalkAnim(); loop = true;
        } else {
            anim = robotIdleAnim(); loop = true;
        }
        RawAnimation raw = RawAnimation.begin();
        raw = loop ? raw.thenLoop(anim) : raw.thenPlay(anim);
        return state.setAnimation(raw);
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() { return this.cache; }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide()) return;
        if (transformCooldown > 0) transformCooldown--;
        if (isTransforming()) {
            transformTimer--;
            if (transformTimer <= 0) {
                if (transformStage == 1 && !isCarMode() && carPoseAnim() != null && transformToCarAnim() != null) {
                    transformStage = 2;
                    transformTimer = 20; // 1s segurando a pose do carro (11_Modo_carro)
                } else {
                    finishTransform();
                }
            }
        }
        // Direção sob comando do jogador montado (modo veículo)
        LivingEntity rider = getControllingPassenger();
        if (rider instanceof Player player && isCarMode() && !isTransforming()) {
            this.yRot = player.getYRot();
            this.setYHeadRot(player.getYRot());
            double speed = 0.55 + carSpeedBonus();
            this.setDeltaMovement(Math.sin(this.yRot * Math.PI / 180.0) * -speed, 0,
                    Math.cos(this.yRot * Math.PI / 180.0) * speed);
            this.move(net.minecraft.world.entity.MoverType.SELF, this.getDeltaMovement());
        }
    }

    private void finishTransform() {
        entityData.set(TRANSFORMING, false);
        transformStage = 0;
        entityData.set(CAR_MODE, !isCarMode());
        var attr = this.getAttribute(Attributes.MOVEMENT_SPEED);
        if (attr != null) {
            attr.setBaseValue(isCarMode() ? 0.42 + carSpeedBonus() : 0.32);
        }
        if (isCarMode()) stopRiding();
    }

    public boolean tryTransform(Player player) {
        if (isTransforming()) return false;
        if (transformToCarAnim() == null && !isCarMode()) {
            if (player != null) player.displayClientMessage(Component.translatable(
                    "message.transformersmod.no_vehicle_mode", modelName())
                    .withStyle(ChatFormatting.YELLOW), true);
            return false;
        }
        boolean hasAllSpark = player != null && player.getInventory().contains(
                new net.minecraft.world.item.ItemStack(ModItems.ALLSPARK.get()));
        if (transformCooldown > 0 && !hasAllSpark) {
            if (player != null) player.displayClientMessage(Component.translatable(
                    "message.transformersmod.transform_cooldown"), true);
            return false;
        }
        entityData.set(TRANSFORMING, true);
        transformStage = 1;
        transformTimer = isCarMode() ? transformToRobotTicks() : transformToCarTicks();
        transformCooldown = 100; // 5s (ou instantâneo com AllSpark)
        this.navigation.stop();
        return true;
    }

    @Override
    public InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (level().isClientSide()) return InteractionResult.SUCCESS;
        if (player.isShiftKeyDown()) {
            tryTransform(player);
            return InteractionResult.CONSUME;
        }
        if (isCarMode() && !isTransforming() && this.getFirstPassenger() == null) {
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
}
