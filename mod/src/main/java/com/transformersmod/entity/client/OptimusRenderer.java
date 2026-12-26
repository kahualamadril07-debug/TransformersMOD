package com.transformersmod.entity.client;

import com.transformersmod.TransformersMod;
import com.transformersmod.entity.OptimusEntity;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib.model.DefaultEntityGeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

public class OptimusRenderer extends GeoEntityRenderer<OptimusEntity> {
    public OptimusRenderer(EntityRendererProvider.Context context) {
        super(context, new DefaultEntityGeoModel<>(ResourceLocation.fromNamespaceAndPath(
                TransformersMod.MODID, "optimus")) {
            @Override public ResourceLocation getModelLocation(OptimusEntity animatable) {
                return ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "geo/entity/optimus.geo.json");
            }
            @Override public ResourceLocation getTextureLocation(OptimusEntity animatable) {
                return ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "textures/entity/optimus.png");
            }
            @Override public ResourceLocation getAnimationResourceLocation(OptimusEntity animatable) {
                return ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "animations/entity/optimus.animation.json");
            }
        });
    }
}
