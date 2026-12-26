package com.transformersmod.entity;

import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.Level;

/**
 * Sideswipe (Revenge of the Fallen, 2009) — Chevy Corvette Stingray GT prateado.
 * Modelo: {@code Sideswipe-GT-V12.bbmodel} (Blockbench), 42 animações originais.
 */
public class SideswipeEntity extends TransformerEntity {
    public SideswipeEntity(EntityType<? extends SideswipeEntity> type, Level level) {
        super(type, level);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return PathfinderMobCreateAttributes();
    }

    private static AttributeSupplier.Builder PathfinderMobCreateAttributes() {
        return createMobAttributes()
                .define(Attributes.MAX_HEALTH, 220.0)
                .define(Attributes.ATTACK_DAMAGE, 14.0)
                .define(Attributes.ATTACK_KNOCKBACK, 1.2)
                .define(Attributes.MOVEMENT_SPEED, 0.32)
                .define(Attributes.FOLLOW_RANGE, 32.0)
                .define(Attributes.ARMOR, 12.0);
    }

    @Override protected String robotIdleAnim()       { return "01_Repouso"; }
    @Override protected String robotWalkAnim()       { return "29_Robo_parado"; }
    @Override protected String robotAttackAnim()     { return "08_Ataque_duplo"; }
    @Override protected String carDriveAnim()        { return "17_Rodagem"; }
    @Override protected String transformToCarAnim()  { return "09_Conversao_GT"; }      // 2.3s
    @Override protected String transformToRobotAnim(){ return "10_Retorno_deslizante"; } // 2.15s
    @Override protected String carPoseAnim()         { return "11_Modo_carro"; }        // 1s
    @Override protected int transformToCarTicks()    { return 46; }
    @Override protected int transformToRobotTicks(){ return 43; }
    @Override protected double carSpeedBonus()       { return 0.55; }
    @Override protected String modelName()           { return "Sideswipe"; }
}
