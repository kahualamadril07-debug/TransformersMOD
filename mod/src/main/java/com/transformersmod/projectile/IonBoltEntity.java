package com.transformersmod.projectile;

import com.transformersmod.entity.ModEntities;
import com.transformersmod.item.ModItems;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.ThrowableItemProjectile;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;

/** Tiro de íon disparado pelo Pulso Ion Blaster / Fusion Cannon. */
public class IonBoltEntity extends ThrowableItemProjectile {
    private float damage = 8.0f;

    public IonBoltEntity(EntityType<? extends IonBoltEntity> type, Level level) {
        super(type, level);
    }

    public IonBoltEntity(Level level, LivingEntity owner, float damage) {
        super(ModEntities.ION_BOLT.get(), owner, level);
        this.damage = damage;
    }

    public void setBoltDamage(float damage) { this.damage = damage; }

    @Override
    protected Item getDefaultItem() {
        return ModItems.ENERGON_SHARD.get();
    }

    @Override
    protected void onHitEntity(EntityHitResult result) {
        super.onHitEntity(result);
        var entity = result.getEntity();
        if (entity instanceof LivingEntity living) {
            living.hurt(this.damageSources().magic(), this.damage);
        }
        this.discard();
    }

    @Override
    protected void onHit(HitResult result) {
        super.onHit(result);
        if (!this.level().isClientSide()) {
            this.level().explode(null, this.getX(), this.getY(), this.getZ(), 0.8f, false,
                    net.minecraft.world.level.Level.ExplosionInteraction.NONE);
            this.discard();
        }
    }
}
