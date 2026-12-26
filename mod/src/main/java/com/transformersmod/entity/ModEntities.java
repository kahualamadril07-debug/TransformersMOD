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

    public static final Supplier<EntityType<OptimusEntity>> OPTIMUS = ENTITIES.register("optimus",
            () -> EntityType.Builder.of(OptimusEntity::new, MobCategory.CREATURE)
                    .sized(5.0f, 7.6f).clientTrackingRange(14).updateInterval(2)
                    .build(ResourceKey.create(Registries.ENTITY_TYPE,
                            ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "optimus"))));
    public static final Supplier<EntityType<BumblebeeEntity>> BUMBLEBEE = ENTITIES.register("bumblebee",
            () -> EntityType.Builder.of(BumblebeeEntity::new, MobCategory.CREATURE)
                    .sized(4.0f, 6.7f).clientTrackingRange(14).updateInterval(2)
                    .build(ResourceKey.create(Registries.ENTITY_TYPE,
                            ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "bumblebee"))));
    public static final Supplier<EntityType<MegatronEntity>> MEGATRON = ENTITIES.register("megatron",
            () -> EntityType.Builder.of(MegatronEntity::new, MobCategory.MONSTER)
                    .sized(4.4f, 8.1f).clientTrackingRange(14).updateInterval(2)
                    .build(ResourceKey.create(Registries.ENTITY_TYPE,
                            ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "megatron"))));
    public static final Supplier<EntityType<StarscreamEntity>> STARSCREAM = ENTITIES.register("starscream",
            () -> EntityType.Builder.of(StarscreamEntity::new, MobCategory.MONSTER)
                    .sized(3.9f, 7.7f).clientTrackingRange(14).updateInterval(2)
                    .build(ResourceKey.create(Registries.ENTITY_TYPE,
                            ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "starscream"))));
    public static final Supplier<EntityType<ArcaEntity>> ARCA = ENTITIES.register("arca",
            () -> EntityType.Builder.of(ArcaEntity::new, MobCategory.MISC)
                    .sized(4.3f, 4.0f).clientTrackingRange(16).updateInterval(2)
                    .build(ResourceKey.create(Registries.ENTITY_TYPE,
                            ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "arca"))));
    public static final Supplier<EntityType<NemesisEntity>> NEMESIS = ENTITIES.register("nemesis",
            () -> EntityType.Builder.of(NemesisEntity::new, MobCategory.MISC)
                    .sized(4.8f, 4.4f).clientTrackingRange(16).updateInterval(2)
                    .build(ResourceKey.create(Registries.ENTITY_TYPE,
                            ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "nemesis"))));

    public static void registerAttributes(EntityAttributeCreationEvent event) {
        event.put(SIDESWIPE.get(), SideswipeEntity.createAttributes().build());
        event.put(PROTOFORM.get(), ProtoformEntity.createAttributes().build());
        event.put(OPTIMUS.get(), OptimusEntity.createAttributes().build());
        event.put(BUMBLEBEE.get(), BumblebeeEntity.createAttributes().build());
        event.put(MEGATRON.get(), MegatronEntity.createAttributes().build());
        event.put(STARSCREAM.get(), StarscreamEntity.createAttributes().build());
        event.put(ARCA.get(), ArcaEntity.createAttributes().build());
        event.put(NEMESIS.get(), NemesisEntity.createAttributes().build());
    }
}
