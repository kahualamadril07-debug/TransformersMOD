package com.transformersmod.entity;

import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.Level;

/**
 * Starscream — modelo Blockbench modelo-blockbench/starscream.bbmodel
 * (hierarquia da Protoforma + acessórios/modo veículo no padrão GT do Sideswipe).
 */
public class StarscreamEntity extends TransformerEntity {
    public StarscreamEntity(EntityType<? extends StarscreamEntity> type, Level level) {
        super(type, level);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return createMobAttributes()
                .define(Attributes.MAX_HEALTH, 210.0)
                .define(Attributes.ATTACK_DAMAGE, 12.0)
                .define(Attributes.ATTACK_KNOCKBACK, 1.0)
                .define(Attributes.MOVEMENT_SPEED, 0.37)
                .define(Attributes.FOLLOW_RANGE, 34.0)
                .define(Attributes.ARMOR, 10.0);
    }

    @Override protected String robotIdleAnim()       { return "02_Repouso"; }
    @Override protected String robotWalkAnim()       { return "04_Caminhada"; }
    @Override protected String robotAttackAnim()     { return "07_Ataque_1_Golpe"; }
    @Override protected String carDriveAnim()        { return "14_Rodagem"; }
    @Override protected String transformToCarAnim()  { return "11_Conversao_Veiculo"; }
    @Override protected String transformToRobotAnim(){ return "12_Retorno_Robo"; }
    @Override protected String carPoseAnim()         { return "13_Modo_Veiculo"; }
    @Override protected int transformToCarTicks()    { return 46; }
    @Override protected int transformToRobotTicks()  { return 43; }
    @Override protected double carSpeedBonus()       { return 0.8; }
    @Override protected String modelName()           { return "Starscream"; }
}
