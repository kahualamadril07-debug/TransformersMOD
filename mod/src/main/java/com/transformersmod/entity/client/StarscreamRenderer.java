package com.transformersmod.entity.client;

import com.transformersmod.TransformersMod;
import com.transformersmod.entity.StarscreamEntity;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib.model.DefaultEntityGeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

public class StarscreamRenderer extends GeoEntityRenderer<StarscreamEntity> {
    public StarscreamRenderer(EntityRendererProvider.Context context) {
        super(context, new DefaultEntityGeoModel<>(ResourceLocation.fromNamespaceAndPath(
                TransformersMod.MODID, "starscream")) {
            @Override public ResourceLocation getModelLocation(StarscreamEntity animatable) {
                return ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "geo/entity/starscream.geo.json");
            }
            @Override public ResourceLocation getTextureLocation(StarscreamEntity animatable) {
                return ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "textures/entity/starscream.png");
            }
            @Override public ResourceLocation getAnimationResourceLocation(StarscreamEntity animatable) {
                return ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "animations/entity/starscream.animation.json");
            }
        });
    }
}
