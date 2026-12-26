package com.transformersmod.entity;

import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.Level;

/**
 * Protoforma Decepticon (template) — modelo {@code protoforma.bbmodel} (Blockbench).
 *
 * <p>ATENÇÃO: este .bbmodel é um TEMPLATE de robô. Ele NÃO tem animações de
 * modo veículo/transformação (só tem os grupos {@code Ancoras_Veiculo} vazios,
 * prontos para receber as peças do carro). Por isso {@code transformToCarAnim}
 * retorna {@code null} e a transformação fica desabilitada até o modo veículo
 * ser modelado no Blockbench seguindo docs/BLOCKBENCH_GUIA.md.</p>
 */
public class ProtoformEntity extends TransformerEntity {
    public ProtoformEntity(EntityType<? extends ProtoformEntity> type, Level level) {
        super(type, level);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return createMobAttributes()
                .define(Attributes.MAX_HEALTH, 160.0)
                .define(Attributes.ATTACK_DAMAGE, 11.0)
                .define(Attributes.ATTACK_KNOCKBACK, 0.8)
                .define(Attributes.MOVEMENT_SPEED, 0.30)
                .define(Attributes.FOLLOW_RANGE, 28.0)
                .define(Attributes.ARMOR, 8.0);
    }

    @Override protected String robotIdleAnim()       { return "02_Repouso"; }
    @Override protected String robotWalkAnim()       { return "04_Caminhada"; }
    @Override protected String robotAttackAnim()     { return "07_Ataque_1_Golpe"; }
    @Override protected String carDriveAnim()        { return "04_Caminhada"; }
    @Override protected String transformToCarAnim()  { return null; } // TODO Blockbench: ver Ancoras_Veiculo
    @Override protected String transformToRobotAnim(){ return "01_Pose_Neutra"; }
    @Override protected String carPoseAnim()         { return "01_Pose_Neutra"; }
    @Override protected int transformToCarTicks()    { return 40; }
    @Override protected int transformToRobotTicks(){ return 20; }
    @Override protected double carSpeedBonus()       { return 0.0; }
    @Override protected String modelName()           { return "Protoforma"; }
}
