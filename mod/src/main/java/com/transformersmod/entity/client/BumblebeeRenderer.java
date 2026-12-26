package com.transformersmod.entity.client;

import com.transformersmod.TransformersMod;
import com.transformersmod.entity.BumblebeeEntity;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib.model.DefaultEntityGeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

public class BumblebeeRenderer extends GeoEntityRenderer<BumblebeeEntity> {
    public BumblebeeRenderer(EntityRendererProvider.Context context) {
        super(context, new DefaultEntityGeoModel<>(ResourceLocation.fromNamespaceAndPath(
                TransformersMod.MODID, "bumblebee")) {
            @Override public ResourceLocation getModelLocation(BumblebeeEntity animatable) {
                return ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "geo/entity/bumblebee.geo.json");
            }
            @Override public ResourceLocation getTextureLocation(BumblebeeEntity animatable) {
                return ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "textures/entity/bumblebee.png");
            }
            @Override public ResourceLocation getAnimationResourceLocation(BumblebeeEntity animatable) {
                return ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "animations/entity/bumblebee.animation.json");
            }
        });
    }
}
