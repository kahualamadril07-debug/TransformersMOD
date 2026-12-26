package com.transformersmod.entity.client;

import com.transformersmod.TransformersMod;
import com.transformersmod.entity.MegatronEntity;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib.model.DefaultEntityGeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

public class MegatronRenderer extends GeoEntityRenderer<MegatronEntity> {
    public MegatronRenderer(EntityRendererProvider.Context context) {
        super(context, new DefaultEntityGeoModel<>(ResourceLocation.fromNamespaceAndPath(
                TransformersMod.MODID, "megatron")) {
            @Override public ResourceLocation getModelLocation(MegatronEntity animatable) {
                return ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "geo/entity/megatron.geo.json");
            }
            @Override public ResourceLocation getTextureLocation(MegatronEntity animatable) {
                return ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "textures/entity/megatron.png");
            }
            @Override public ResourceLocation getAnimationResourceLocation(MegatronEntity animatable) {
                return ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "animations/entity/megatron.animation.json");
            }
        });
    }
}
