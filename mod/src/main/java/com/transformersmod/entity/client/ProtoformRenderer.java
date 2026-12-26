package com.transformersmod.entity.client;

import com.transformersmod.TransformersMod;
import com.transformersmod.entity.ProtoformEntity;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib.model.DefaultEntityGeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

public class ProtoformRenderer extends GeoEntityRenderer<ProtoformEntity> {
    public ProtoformRenderer(EntityRendererProvider.Context context) {
        super(context, new DefaultEntityGeoModel<>(ResourceLocation.fromNamespaceAndPath(
                TransformersMod.MODID, "protoform")) {
            @Override public ResourceLocation getModelLocation(ProtoformEntity animatable) {
                return ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "geo/entity/protoforma.geo.json");
            }
            @Override public ResourceLocation getTextureLocation(ProtoformEntity animatable) {
                return ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "textures/entity/protoforma.png");
            }
            @Override public ResourceLocation getAnimationResourceLocation(ProtoformEntity animatable) {
                return ResourceLocation.fromNamespaceAndPath(TransformersMod.MODID, "animations/entity/protoforma.animation.json");
            }
        });
    }
}
