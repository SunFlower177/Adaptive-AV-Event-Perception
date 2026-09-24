"""Pinned LanguageBind confirmation encoder using the preserved local model classes."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
import numpy as np
from research.artifacts import ROOT,sha256
from research.features import FrozenFeatures,normalized_scores
from research.corruptions import CorruptedFeatures
from research.runtime import configure

def pinned_model(lock,device):
    import torch
    from torch import nn
    from languagebind.languagebindmodel.languagebind import LanguageBind,model_dict
    # Preserve the release's branch order: the final image branch supplies text.
    model=LanguageBind.__new__(LanguageBind)
    nn.Module.__init__(model)
    model.use_temp=True
    encoders={};projections={};scales={};configs={};loading={}
    for modality,name in (("video","LanguageBind_Video_FT"),("audio","LanguageBind_Audio_FT"),
                          ("image","LanguageBind_Image")):
        entry=lock["models"]["LanguageBind/"+name]
        branch,info=model_dict[modality].from_pretrained(str(ROOT/entry["directory"]),
            local_files_only=True,output_loading_info=True)
        loading[modality]=info
        if any(info.get(key) for key in ("missing_keys","unexpected_keys","mismatched_keys","error_msgs")):
            raise RuntimeError(f"LanguageBind {modality} checkpoint did not load exactly: {info}")
        encoders[modality]=branch.vision_model
        projections[modality]=branch.visual_projection
        scales[modality]=nn.Parameter(branch.logit_scale.detach().clone(),requires_grad=False)
        configs[modality]=branch.config
        if modality=="image":
            encoders["language"]=branch.text_model
            projections["language"]=branch.text_projection
    model.modality_encoder=nn.ModuleDict(encoders)
    model.modality_proj=nn.ModuleDict(projections)
    model.modality_scale=nn.ParameterDict(scales)
    model.modality_config=configs
    model.loading_info=loading
    model.to(device).eval().requires_grad_(False)
    return model

class LanguageBindFeatures(FrozenFeatures):
    def __init__(self,labels,checkpoint_lock,audio_window_seconds=2.0,device="cuda"):
        super().__init__(labels,checkpoint_lock,audio_window_seconds)
        self.device=device
        code_root=ROOT/"languagebind/languagebindmodel/languagebind"
        self.spec|={"backbone":"LanguageBind image/audio/video branches","device":device,"precision":"float32",
            "prompts":"A "+ "{label with underscores replaced by spaces, lowercase}",
            "visual_mode":"single image for segment; video encoder with eight frames for offline global/refinement",
            "audio_resampling":"shared prefix-local native-to-48k adapter, followed by released LanguageBind 48k-to-16k transform",
            "video_preprocessing":"released normalization/resize/crop, random horizontal flip omitted deterministically",
            "languagebind_code_sha256":{p.relative_to(code_root).as_posix():sha256(p) for p in sorted(code_root.rglob("*.py"))}}
        self.spec["code"]["research/languagebind_features.py"]=sha256(Path(__file__))
        self.spec_hash=hashlib.sha256(json.dumps(self.spec,sort_keys=True).encode()).hexdigest()

    @property
    def model(self):
        if self._model is None:
            configure()
            import torch
            from research.compat import enable_legacy_torchvision
            enable_legacy_torchvision()
            from data_transforms import AudioTransform
            from languagebind.languagebindmodel.languagebind import LanguageBindImageTokenizer
            self._model=pinned_model(self.lock,self.device)
            image=self.lock["models"]["LanguageBind/LanguageBind_Image"]
            tokenizer=LanguageBindImageTokenizer.from_pretrained(str(ROOT/image["directory"]),local_files_only=True)
            text=tokenizer(["A "+label.replace("_"," ").lower() for label in self.labels],
                           max_length=77,padding="max_length",truncation=True,return_tensors="pt").to(self.device)
            with torch.no_grad():embedding=self._model({"language":text})["language"]
            self.text_a,self.text_v=embedding,embedding
            self.audio_transform=AudioTransform(model="language_bind")
        return self._model

    def encode(self,waveform,frames):
        import torch
        from torchvision.transforms import Compose
        from research.compat import enable_legacy_torchvision
        enable_legacy_torchvision()
        from data_transforms import language_bind_image_transform,language_bind_video_transform
        model=self.model
        tensor=torch.from_numpy(np.asarray(frames).copy()).permute(0,3,1,2)
        if len(frames)==1:
            mode="image";visual=language_bind_image_transform(tensor)
        elif len(frames)==8:
            mode="video";visual=Compose(language_bind_video_transform.transforms[:-1])(
                tensor.permute(1,0,2,3)).unsqueeze(0)
        else:raise ValueError("LanguageBind confirmation requires one image or eight video frames")
        audio=self.audio_transform((torch.from_numpy(np.asarray(waveform)[None].copy()),48000))
        with torch.no_grad():
            embeddings=model({"audio":{"pixel_values":audio.to(self.device)},
                              mode:{"pixel_values":visual.to(self.device)}})
            fa,fv=embeddings["audio"],embeddings[mode]
            pa,pv=normalized_scores(fa@self.text_a.T),normalized_scores(fv@self.text_v.T)
        if str(self.device).startswith("cuda"):torch.cuda.synchronize()
        outputs={key:value.detach().cpu().float().numpy() for key,value in
                 {"audio_features":fa,"visual_features":fv,"audio_scores":pa,"visual_scores":pv}.items()}
        if not all(np.isfinite(value).all() for value in outputs.values()):
            raise ArithmeticError("LanguageBind returned non-finite values")
        return outputs

class CorruptedLanguageBindFeatures(CorruptedFeatures,LanguageBindFeatures):
    """Apply identical sensor corruption definitions before the LanguageBind encoder."""
    pass
