package com.transformersmod.entity.client;

import com.transformersmod.TransformersMod;
import com.transformersmod.entity.NemesisEntity;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib.model.DefaultEntityGeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

public class NemesisRenderer extends GeoEntityRenderer<NemesisEntity> {
    public NemesisRenderer(EntityRendererProvider.Context context) {
        super(context, new DefaultEntityGeoModel<>(ResourceLocation.fromNamespaceAndPath(
                TransformersMod.MODID, "nemesis")) {
            @Override public ResourceLocation getModelLocation(NemesisEntity animatable) {
                return ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "geo/entity/nemesis.geo.json");
            }
            @Override public ResourceLocation getTextureLocation(NemesisEntity animatable) {
                return ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "textures/entity/nemesis.png");
            }
            @Override public ResourceLocation getAnimationResourceLocation(NemesisEntity animatable) {
                return ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "animations/entity/nemesis.animation.json");
            }
        });
    }
}
