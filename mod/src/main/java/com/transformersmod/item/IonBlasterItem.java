package com.transformersmod.item;

import com.transformersmod.projectile.IonBoltEntity;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** Pulso Ion Blaster (arma de braço do Sideswipe) / Fusion Cannon em versão maior. */
public class IonBlasterItem extends Item {
    private final float damage;
    private final int cooldownTicks;
    private final float speed;

    public IonBlasterItem(Properties properties, float damage, int cooldownTicks, float speed) {
        super(properties);
        this.damage = damage;
        this.cooldownTicks = cooldownTicks;
        this.speed = speed;
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        player.getCooldowns().addCooldown(this, cooldownTicks);
        level.playSound(null, player.getX(), player.getEyeY(), player.getZ(),
                SoundEvents.BLAZE_SHOOT, SoundSource.PLAYERS, 1.0f, 0.6f);
        if (!level.isClientSide()) {
            IonBoltEntity bolt = new IonBoltEntity(level, player, damage);
            Vec3 eye = player.getEyePosition();
            bolt.setPos(eye.x, eye.y - 0.1, eye.z);
            Vec3 look = player.getLookAngle();
            bolt.setDeltaMovement(look.x * speed, look.y * speed, look.z * speed);
            bolt.setBoltDamage(damage);
            level.addFreshEntity(bolt);
        }
        player.swing(hand);
        return InteractionResultHolder.consume(stack);
    }
}
