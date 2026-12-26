package com.transformersmod.entity;

import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.Level;

/** Nemesis — modelo Blockbench modelos-blockbench/nemesis.bbmodel */
public class NemesisEntity extends SpaceshipEntity {
    public NemesisEntity(EntityType<? extends NemesisEntity> type, Level level) {
        super(type, level);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return createMobAttributes()
                .define(Attributes.MAX_HEALTH, 500.0)
                .define(Attributes.MOVEMENT_SPEED, 0.0)
                .define(Attributes.FOLLOW_RANGE, 0.0)
                .define(Attributes.ARMOR, 24.0);
    }
}
