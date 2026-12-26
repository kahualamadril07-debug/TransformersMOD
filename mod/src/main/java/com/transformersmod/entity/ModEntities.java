package com.transformersmod.entity;

import com.transformersmod.TransformersMod;
import com.transformersmod.projectile.IonBoltEntity;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.function.Supplier;

public class ModEntities {
    public static final DeferredRegister<EntityType<?>> ENTITIES =
            DeferredRegister.create(Registries.ENTITY_TYPE, TransformersMod.MODID);

    // Sideswipe: caixa do .bbmodel 79.3 x 104.0 unidades -> ~4.96 x 6.5 blocos
    public static final Supplier<EntityType<SideswipeEntity>> SIDESWIPE = ENTITIES.register("sideswipe",
            () -> EntityType.Builder.of(SideswipeEntity::new, MobCategory.CREATURE)
                    .sized(4.9f, 6.5f)
                    .clientTrackingRange(14).updateInterval(2)
                    .build(ResourceKey.create(Registries.ENTITY_TYPE,
                            ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "sideswipe"))));

    // Protoforma: caixa 67.2 x 114.8 unidades -> ~4.2 x 7.2 blocos
    public static final Supplier<EntityType<ProtoformEntity>> PROTOFORM = ENTITIES.register("protoform",
            () -> EntityType.Builder.of(ProtoformEntity::new, MobCategory.MONSTER)
                    .sized(4.2f, 7.2f)
                    .clientTrackingRange(14).updateInterval(2)
                    .build(ResourceKey.create(Registries.ENTITY_TYPE,
                            ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "protoform"))));

    public static final Supplier<EntityType<IonBoltEntity>> ION_BOLT = ENTITIES.register("ion_bolt",
            () -> EntityType.Builder.<IonBoltEntity>of(IonBoltEntity::new, MobCategory.MISC)
                    .sized(0.4f, 0.4f).clientTrackingRange(6).updateInterval(1)
                    .build(ResourceKey.create(Registries.ENTITY_TYPE,
                            ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "ion_bolt"))));

    public static void registerAttributes(EntityAttributeCreationEvent event) {
        event.put(SIDESWIPE.get(), SideswipeEntity.createAttributes().build());
        event.put(PROTOFORM.get(), ProtoformEntity.createAttributes().build());
    }
}
